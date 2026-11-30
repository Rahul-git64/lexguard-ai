"""Score the frozen challenge suite (and the real-world probe, once verified) -> reports/eval_challenge.json.

Uses ml_engine.hybrid.HybridPredictor, so the val-chosen ensemble is scored automatically when
artifacts/transformer/ and artifacts/model/ensemble_config.json are present.

Never reads data/processed/test.jsonl (AGENTS.md §4). Schema: gates/REPORT_SCHEMAS.md.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from sklearn.metrics import f1_score

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data_pipeline.schema import LABELS  # noqa: E402
from data_pipeline.testset_schema import ChallengeRow, ProbeRow  # noqa: E402
from ml_engine.ensemble import CONFIG_PATH  # noqa: E402
from ml_engine.hybrid import HybridPredictor  # noqa: E402
from ml_engine.predict import UnTrapPredictor  # noqa: E402

CHALLENGE_PATH = ROOT / "data" / "challenge" / "challenge_v1.jsonl"
PROBE_PATH = ROOT / "data" / "probe" / "real_world_in.jsonl"
OUT_REPORT = ROOT / "reports" / "eval_challenge.json"
SEED = 42
N_RESAMPLES = 1000
N_WORST = 10


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def _labels_matrix(dicts: list[dict[str, int]]) -> np.ndarray:
    return np.array([[int(d[lbl]) for lbl in LABELS] for d in dicts], dtype=np.int32).reshape(-1, len(LABELS))


def _binarize(probs: np.ndarray, thresholds: dict[str, float]) -> np.ndarray:
    cols = [(probs[:, k] >= float(thresholds[lbl])).astype(np.int32) for k, lbl in enumerate(LABELS)]
    return np.column_stack(cols).reshape(-1, len(LABELS))


def _macro_f1(y: np.ndarray, p: np.ndarray) -> float:
    return float(np.mean([f1_score(y[:, k], p[:, k], zero_division=0) for k in range(len(LABELS))]))


def _per_label_f1(y: np.ndarray, p: np.ndarray) -> dict[str, float]:
    return {lbl: round(float(f1_score(y[:, k], p[:, k], zero_division=0)), 4) for k, lbl in enumerate(LABELS)}


def bootstrap_ci(
    y: np.ndarray, p: np.ndarray, n_resamples: int = N_RESAMPLES, seed: int = SEED
) -> list[float]:
    """95% percentile bootstrap CI of macro F1 over items (seed 42)."""
    rng = np.random.default_rng(seed)
    n = len(y)
    samples = [_macro_f1(y[idx], p[idx]) for idx in (rng.integers(0, n, size=n) for _ in range(n_resamples))]
    lo, hi = np.percentile(samples, [2.5, 97.5])
    return [round(float(lo), 4), round(float(hi), 4)]


def _as_dict(vec: np.ndarray) -> dict[str, int]:
    return {lbl: int(vec[k]) for k, lbl in enumerate(LABELS)}


def worst_errors(
    ids: list[str],
    texts: list[str],
    y: np.ndarray,
    pred: np.ndarray,
    probs: np.ndarray,
    thresholds: dict[str, float],
    extra: list[dict],
    n: int = N_WORST,
) -> list[dict]:
    """Items with a wrong label vector, ranked by the largest |prob - threshold| on a wrong label."""
    thr = np.array([float(thresholds[lbl]) for lbl in LABELS])
    severity = (np.abs(probs - thr) * (pred != y)).max(axis=1)
    wrong = np.where((pred != y).any(axis=1))[0]
    order = wrong[np.argsort(-severity[wrong], kind="stable")][:n]
    return [
        {
            "id": ids[i],
            "gold": _as_dict(y[i]),
            "pred": _as_dict(pred[i]),
            "probs": {lbl: round(float(probs[i, k]), 4) for k, lbl in enumerate(LABELS)},
            "margin": round(float(severity[i]), 4),
            "text": texts[i][:300],
            **extra[i],
        }
        for i in order
    ]


def _component_scores(predictor: HybridPredictor, texts: list[str], y: np.ndarray) -> dict[str, dict]:
    """Macro F1 of each single component with its own val-tuned thresholds."""
    base = UnTrapPredictor()
    p_lgb, _ = base.predict_proba_matrix(texts)
    by: dict[str, dict] = {
        "lightgbm": {"macro_f1": round(_macro_f1(y, _binarize(p_lgb, base.thresholds)), 4)}
    }
    if predictor.tr is not None and CONFIG_PATH.exists():
        thr = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))["candidates"]["transformer"]["thresholds"]
        by["transformer"] = {
            "macro_f1": round(_macro_f1(y, _binarize(predictor.tr.predict_proba(texts), thr)), 4)
        }
    else:
        by["transformer"] = {"macro_f1": None, "note": "artifacts/transformer/ not present"}
    return by


def score_challenge(predictor: HybridPredictor) -> dict[str, object]:
    raw = _read_jsonl(CHALLENGE_PATH)
    if not raw:
        raise SystemExit(
            f"{CHALLENGE_PATH} is missing or empty; run python -m scripts.build_challenge_v1 first."
        )
    rows = [ChallengeRow.model_validate(r) for r in raw]
    texts = [r.text for r in rows]
    y = _labels_matrix([r.labels for r in rows])
    probs, _ = predictor.predict_proba_matrix(texts)
    pred = _binarize(probs, predictor.thresholds)
    exact = (pred == y).all(axis=1)

    by_cat: dict[str, list[bool]] = defaultdict(list)
    pairs: dict[str, list[int]] = defaultdict(list)
    groups: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        by_cat[r.category].append(bool(exact[i]))
        if r.pair_id:
            pairs[r.pair_id].append(i)
        if r.group_id:
            groups[r.group_id].append(i)
    pair_ok = [all(exact[i] for i in idx) for idx in pairs.values()]
    group_ok = [all((pred[i] == pred[idx[0]]).all() for i in idx) for idx in groups.values()]

    return {
        "n": len(rows),
        "coverage": round(len(probs) / len(raw), 4),
        "macro_f1": round(_macro_f1(y, pred), 4),
        "macro_f1_ci95": bootstrap_ci(y, pred),
        "per_label_f1": _per_label_f1(y, pred),
        "accuracy_by_category": {c: round(float(np.mean(v)), 4) for c, v in sorted(by_cat.items())},
        "contrast_pair_accuracy": round(float(np.mean(pair_ok)), 4) if pair_ok else None,
        "n_contrast_pairs": len(pair_ok),
        "invariance_consistency": round(float(np.mean(group_ok)), 4) if group_ok else None,
        "n_invariance_groups": len(group_ok),
        "exact_match_accuracy": round(float(exact.mean()), 4),
        "by_scorer": _component_scores(predictor, texts, y),
        "worst_errors": worst_errors(
            [r.id for r in rows],
            texts,
            y,
            pred,
            probs,
            predictor.thresholds,
            extra=[{"category": r.category} for r in rows],
        ),
    }


def score_probe(predictor: HybridPredictor) -> dict[str, object]:
    rows = [ProbeRow.model_validate(r) for r in _read_jsonl(PROBE_PATH)]
    verified = [r for r in rows if r.final_labels is not None]
    if not verified:
        return {
            "n": 0,
            "coverage": 1.0,
            "macro_f1": None,
            "macro_f1_ci95": None,
            "per_label_f1": {lbl: None for lbl in LABELS},
            "false_alarm_rate": None,
            "n_in_file": len(rows),
            "errors": [],
        }
    texts = [r.text for r in verified]
    y = _labels_matrix([r.final_labels for r in verified if r.final_labels is not None])
    probs, _ = predictor.predict_proba_matrix(texts)
    pred = _binarize(probs, predictor.thresholds)
    fair = y.sum(axis=1) == 0
    return {
        "n": len(verified),
        "coverage": round(len(probs) / len(verified), 4),
        "macro_f1": round(_macro_f1(y, pred), 4),
        "macro_f1_ci95": bootstrap_ci(y, pred),
        "per_label_f1": _per_label_f1(y, pred),
        "false_alarm_rate": round(float(pred[fair].any(axis=1).mean()), 4) if fair.any() else None,
        "fair_clauses": int(fair.sum()),
        "n_in_file": len(rows),
        "errors": worst_errors(
            [r.id for r in verified],
            texts,
            y,
            pred,
            probs,
            predictor.thresholds,
            extra=[{"source_url": r.source_url} for r in verified],
        ),
    }


def compute_report() -> dict[str, object]:
    predictor = HybridPredictor()
    return {
        "scorer": predictor.scorer,
        "scorer_description": predictor.description,
        "challenge": score_challenge(predictor),
        "probe": score_probe(predictor),
    }


def main() -> None:
    report = compute_report()
    OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    OUT_REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    ch: dict = report["challenge"]  # type: ignore[assignment]
    keys = (
        "n",
        "coverage",
        "macro_f1",
        "macro_f1_ci95",
        "per_label_f1",
        "accuracy_by_category",
        "contrast_pair_accuracy",
        "invariance_consistency",
        "by_scorer",
    )
    summary = {"scorer": report["scorer"], **{k: ch[k] for k in keys}, "probe_n": report["probe"]["n"]}  # type: ignore[index]
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
