"""Offline CPU multi-label clause & document prediction, monotonic A-F grading, and SHAP output."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import lightgbm as lgb
import numpy as np
import scipy.sparse as sp

from data_pipeline.schema import LABELS
from ml_engine.explain import TreeShapExplainer
from ml_engine.features import ClauseFeaturizer
from ml_engine.thresholds import load_thresholds

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_DIR = ROOT / "artifacts" / "model"

GRADE_ORDER: dict[str, int] = {"A": 0, "B": 1, "C": 2, "D": 3, "F": 4}


def probabilities_to_grade_and_score(probs: dict[str, float]) -> tuple[str, float]:
    """Map calibrated label probabilities monotonically onto Grade A-F and a 0-100 risk score.

    Grade rules (strictly monotonic in every label probability):
      - Grade A: max_p < 0.20 (clean / consumer-protective)
      - Grade B: 0.20 <= max_p < 0.40 (low risk, below borderline)
      - Grade C: 0.40 <= max_p < 0.75 (borderline; never escalated to D or F)
      - Grade D: 0.75 <= max_p < 0.88 and < 2 labels >= 0.75 (single high-confidence trap)
      - Grade F: max_p >= 0.88 or >= 2 labels >= 0.75 (severe or multi-trap predatory clause/doc)
    """
    vals = [float(np.clip(probs[lbl], 0.0, 1.0)) for lbl in LABELS]
    max_p = max(vals)
    sorted_desc = sorted(vals, reverse=True)
    secondary_sum = sum(sorted_desc[1:])
    n_high = sum(1 for v in vals if v >= 0.75)

    raw_score = 100.0 * min(1.0, 0.85 * max_p + 0.05 * secondary_sum)
    risk_score = round(raw_score, 2)

    if max_p < 0.20:
        grade = "A"
    elif max_p < 0.40:
        grade = "B"
    elif max_p < 0.75:
        grade = "C"
    elif max_p < 0.88 and n_high < 2:
        grade = "D"
    else:
        grade = "F"

    return grade, risk_score


class UnTrapPredictor:
    """Fast local CPU LightGBM + exact TreeSHAP multi-label classifier."""

    def __init__(self, model_dir: Path = DEFAULT_MODEL_DIR) -> None:
        self.model_dir = Path(model_dir)
        featurizer_path = self.model_dir / "featurizer.joblib"
        thresholds_path = self.model_dir / "thresholds.json"
        meta_path = self.model_dir / "feature_meta.json"

        if not featurizer_path.exists() or not thresholds_path.exists():
            raise FileNotFoundError(
                f"Missing serialized model artifacts in {self.model_dir}. "
                "Run `python -m ml_engine.train` first."
            )

        self.featurizer: ClauseFeaturizer = joblib.load(featurizer_path)
        self.thresholds_bundle: dict[str, object] = load_thresholds(thresholds_path)
        self.thresholds: dict[str, float] = {
            lbl: float(self.thresholds_bundle["thresholds"][lbl])  # type: ignore[index]
            for lbl in LABELS
        }
        self.meta: dict[str, object] = (
            json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        )

        self.boosters: dict[str, lgb.Booster] = {}
        for lbl in LABELS:
            model_file = self.model_dir / f"lgbm_{lbl}.txt"
            if not model_file.exists():
                raise FileNotFoundError(f"Missing LightGBM booster: {model_file}")
            booster = lgb.Booster(model_file=str(model_file))
            booster.params["num_threads"] = 1
            self.boosters[lbl] = booster

        self.feature_names = self.featurizer.feature_names()
        self.explainer = TreeShapExplainer(self.boosters, self.feature_names)

    def predict_proba_matrix(self, texts: list[str]) -> tuple[np.ndarray, sp.csr_matrix]:
        """Return (probs [N, 4], CSR feature matrix [N, M]) for a batch of clauses."""
        X = self.featurizer.transform(texts)
        cols = [
            np.asarray(self.boosters[lbl].predict(X, num_threads=1), dtype=np.float64)
            for lbl in LABELS
        ]
        return np.column_stack(cols), X

    def predict_clause(
        self,
        text: str,
        include_shap: bool = False,
        shap_for_all_triggered_only: bool = True,
        top_k_shap: int = 5,
    ) -> dict[str, object]:
        """Predict probabilities, triggered labels, grade, risk score, and optional TreeSHAP."""
        probs_mat, X = self.predict_proba_matrix([text])
        row_probs = probs_mat[0]

        probs_dict = {lbl: round(float(row_probs[k]), 6) for k, lbl in enumerate(LABELS)}
        triggered = [lbl for k, lbl in enumerate(LABELS) if float(row_probs[k]) >= self.thresholds[lbl]]
        grade, risk_score = probabilities_to_grade_and_score(probs_dict)

        out: dict[str, object] = {
            "text": text,
            "labels": triggered,
            "probabilities": probs_dict,
            "grade": grade,
            "risk_score": risk_score,
        }

        if include_shap:
            target_labels = triggered if (shap_for_all_triggered_only and triggered) else [
                LABELS[int(np.argmax(row_probs))]
            ]
            shap_by_label: dict[str, list[dict[str, str | float]]] = {}
            flat_tokens: list[dict[str, str | float]] = []
            max_add_err = 0.0
            for lbl in target_labels:
                res = self.explainer.explain_row(
                    X[0],
                    lbl,
                    top_k=top_k_shap,
                    positive_only=lbl in triggered,
                )
                max_add_err = max(max_add_err, res.additivity_error)
                tok_dicts = [t.to_dict() for t in res.top_tokens]
                shap_by_label[lbl] = tok_dicts
                for td in tok_dicts:
                    flat_tokens.append({"token": td["token"], "weight": td["weight"], "label": lbl})
            out["shap_by_label"] = shap_by_label
            out["shap_tokens"] = flat_tokens
            out["shap_additivity_error"] = max_add_err

        return out

    def predict_document(
        self,
        clauses: list[str],
        source_pages: list[int] | None = None,
        include_shap: bool = True,
    ) -> dict[str, object]:
        """Score a multi-clause contract and aggregate into a document-level verdict."""
        if not clauses:
            return {
                "grade": "A",
                "risk_score": 0.0,
                "triggered_labels": [],
                "flagged_clauses": [],
            }

        probs_mat, X = self.predict_proba_matrix(clauses)
        max_probs_per_label = {
            lbl: float(probs_mat[:, k].max()) for k, lbl in enumerate(LABELS)
        }

        triggered_set: list[str] = []
        flagged_clauses: list[dict[str, object]] = []

        for idx, clause_text in enumerate(clauses):
            row_p = probs_mat[idx]
            clause_labels = [
                lbl for k, lbl in enumerate(LABELS) if float(row_p[k]) >= self.thresholds[lbl]
            ]
            if not clause_labels:
                continue
            for lbl in clause_labels:
                if lbl not in triggered_set:
                    triggered_set.append(lbl)

            clause_probs = {lbl: round(float(row_p[k]), 4) for k, lbl in enumerate(LABELS)}
            shap_tokens: list[dict[str, str | float]] = []
            if include_shap:
                for lbl in clause_labels:
                    res = self.explainer.explain_row(X[idx], lbl, top_k=5, positive_only=True)
                    for t in res.top_tokens:
                        shap_tokens.append({"token": t.token, "weight": round(t.weight, 4)})

            flagged_clauses.append(
                {
                    "text": clause_text,
                    "source_page": source_pages[idx] if source_pages is not None else 1,
                    "labels": clause_labels,
                    "probabilities": clause_probs,
                    "shap_tokens": shap_tokens,
                }
            )

        doc_grade, doc_risk_score = probabilities_to_grade_and_score(max_probs_per_label)
        return {
            "grade": doc_grade,
            "risk_score": doc_risk_score,
            "triggered_labels": triggered_set,
            "max_probabilities": {k: round(v, 4) for k, v in max_probs_per_label.items()},
            "flagged_clauses": flagged_clauses,
        }
