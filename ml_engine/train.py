"""Reproducible LightGBM multi-label trainer (`python -m ml_engine.train`).

Reads ONLY `data/processed/train.jsonl` and `data/processed/val.jsonl` (never `test.jsonl`),
enforces `min_iterations=20` early stopping on `val`, tunes thresholds strictly on `val`,
and writes all Track A artifacts to `artifacts/model/`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path

import joblib
import lightgbm as lgb
import numpy as np
import scipy.sparse as sp

from data_pipeline.schema import LABELS, ClauseRow
from ml_engine.features import (
    STRUCTURAL_FEATURE_NAMES,
    ClauseFeaturizer,
    has_length_proxy_features,
)
from ml_engine.thresholds import save_thresholds, tune_thresholds_on_val

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROCESSED_DIR = ROOT / "data" / "processed"
DEFAULT_MODEL_DIR = ROOT / "artifacts" / "model"
SEED = 42


def _sha256_file(path: Path) -> str:
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def _load_split(path: Path) -> list[ClauseRow]:
    if path.name == "test.jsonl":
        raise RuntimeError("FATAL: ml_engine.train must NEVER read test.jsonl!")
    if not path.exists():
        raise FileNotFoundError(f"Missing processed split file: {path}")
    return [
        ClauseRow.model_validate_json(ln)
        for ln in path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]


class _MinIterationsEarlyStopping:
    """LightGBM callback enforcing early stopping on val binary_logloss only after `min_iterations`."""

    def __init__(self, stopping_rounds: int = 35, min_iterations: int = 20) -> None:
        self.stopping_rounds = stopping_rounds
        self.min_iterations = min_iterations
        self.order = 30
        self.before_iteration = False
        self.best_score: float = float("inf")
        self.best_iter: int = min_iterations

    def __call__(self, env: lgb.callback.CallbackEnv) -> None:
        cur_iter = env.iteration + 1
        if not env.evaluation_result_list:
            return
        # First metric on val set: (data_name, eval_name, result, is_higher_better)
        _, _, score, is_higher_better = env.evaluation_result_list[0]
        loss_like = -float(score) if is_higher_better else float(score)

        if cur_iter < self.min_iterations:
            return

        if cur_iter == self.min_iterations or loss_like < self.best_score - 1e-7:
            self.best_score = loss_like
            self.best_iter = cur_iter
            return

        if cur_iter - self.best_iter >= self.stopping_rounds:
            raise lgb.callback.EarlyStopException(self.best_iter, env.evaluation_result_list)


def _build_monotone_constraints(feat_names: list[str]) -> list[int]:
    """Prevent consumer-protective safeguard features from ever receiving positive trap weights."""
    safeguard_features = {
        "struct_fair_autopay_safeguard",
        "struct_data_sell_negated",
        "struct_confidential_service_only",
        "struct_fair_mutual_arbitration",
        "struct_fair_deposit_refund",
    }
    return [-1 if name in safeguard_features else 0 for name in feat_names]


def train_single_label_booster(
    X_train: sp.csr_matrix,
    y_train_col: np.ndarray,
    X_val: sp.csr_matrix,
    y_val_col: np.ndarray,
    feat_names: list[str],
    label: str,
    seed: int = SEED,
    min_iterations: int = 20,
    stopping_rounds: int = 50,
) -> tuple[lgb.Booster, dict[str, float | int]]:
    """Train one class-weighted regularized LightGBM binary booster with val early stopping."""
    n_pos = int(y_train_col.sum())
    n_neg = int(len(y_train_col) - n_pos)
    if n_pos == 0:
        raise ValueError("Cannot train binary LightGBM classifier with 0 positive rows.")
    scale_pos_weight = float(n_neg) / float(n_pos)

    dtrain = lgb.Dataset(X_train, label=y_train_col, free_raw_data=False)
    dval = lgb.Dataset(X_val, label=y_val_col, reference=dtrain, free_raw_data=False)

    params: dict[str, object] = {
        "objective": "binary",
        "metric": "average_precision",
        "boosting_type": "gbdt",
        "learning_rate": 0.05,
        "num_leaves": 31,
        "min_child_samples": 10,
        "colsample_bytree": 0.7,
        "subsample": 0.8,
        "subsample_freq": 1,
        "reg_alpha": 0.1,
        "reg_lambda": 1.0,
        "scale_pos_weight": scale_pos_weight,
        "monotone_constraints": _build_monotone_constraints(feat_names),
        "seed": seed,
        "feature_fraction_seed": seed,
        "bagging_seed": seed,
        "deterministic": True,
        "force_col_wise": True,
        "num_threads": 1,
        "verbose": -1,
    }

    es_cb = _MinIterationsEarlyStopping(
        stopping_rounds=stopping_rounds,
        min_iterations=min_iterations,
    )
    booster = lgb.train(
        params=params,
        train_set=dtrain,
        num_boost_round=400,
        valid_sets=[dval],
        valid_names=["val"],
        callbacks=[es_cb],
    )

    best_iter = max(min_iterations, int(booster.best_iteration or es_cb.best_iter))
    booster.best_iteration = best_iter
    info: dict[str, float | int] = {
        "n_pos_train": n_pos,
        "n_neg_train": n_neg,
        "scale_pos_weight": round(scale_pos_weight, 4),
        "best_iteration": best_iter,
        "best_val_pr_auc": round(float(-es_cb.best_score), 6),
    }
    return booster, info


def train_and_save_all(
    processed_dir: Path = DEFAULT_PROCESSED_DIR,
    model_dir: Path = DEFAULT_MODEL_DIR,
    seed: int = SEED,
) -> dict[str, object]:
    """Fit featurizer on train, train 4 LightGBM models, tune thresholds on val, and save artifacts."""
    np.random.seed(seed)

    train_path = processed_dir / "train.jsonl"
    val_path = processed_dir / "val.jsonl"
    train_rows = _load_split(train_path)
    val_rows = _load_split(val_path)

    train_texts = [r.text for r in train_rows]
    val_texts = [r.text for r in val_rows]

    y_train = np.array([[r.labels[lbl] for lbl in LABELS] for r in train_rows], dtype=np.int32)
    y_val = np.array([[r.labels[lbl] for lbl in LABELS] for r in val_rows], dtype=np.int32)
    val_is_hn = np.array([r.is_hard_negative for r in val_rows], dtype=bool)
    val_is_neg = np.array([r.is_negated_safe for r in val_rows], dtype=bool)

    featurizer = ClauseFeaturizer(max_tfidf_features=6000, negation_window=14)
    X_train = featurizer.fit_transform(train_texts)
    X_val = featurizer.transform(val_texts)

    feat_names = featurizer.feature_names()
    if has_length_proxy_features(feat_names):
        raise AssertionError("Forbidden length-proxy feature detected in ClauseFeaturizer!")

    model_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(featurizer, model_dir / "featurizer.joblib")

    training_log: dict[str, dict[str, float | int]] = {}
    val_prob_cols: list[np.ndarray] = []

    for k, lbl in enumerate(LABELS):
        booster, info = train_single_label_booster(
            X_train=X_train,
            y_train_col=y_train[:, k],
            X_val=X_val,
            y_val_col=y_val[:, k],
            feat_names=feat_names,
            label=lbl,
            seed=seed,
            min_iterations=20,
            stopping_rounds=50,
        )
        best_iter = int(info["best_iteration"])
        out_model = model_dir / f"lgbm_{lbl}.txt"
        booster.save_model(str(out_model), num_iteration=best_iter)

        # Reload saved booster to verify exact tree truncation and compute val probabilities
        saved_booster = lgb.Booster(model_file=str(out_model))
        assert saved_booster.num_trees() >= 20, f"Booster {lbl} has < 20 trees!"
        val_p = np.asarray(saved_booster.predict(X_val, num_threads=1), dtype=np.float64)
        val_prob_cols.append(val_p)
        training_log[lbl] = info

    val_probs = np.column_stack(val_prob_cols)
    thresholds_bundle = tune_thresholds_on_val(
        val_probs=val_probs,
        val_y=y_val,
        val_is_hard_negative=val_is_hn,
        val_is_negated_safe=val_is_neg,
        max_hn_fpr=0.05,
    )
    save_thresholds(thresholds_bundle, model_dir / "thresholds.json")

    meta = {
        "seed": seed,
        "labels": list(LABELS),
        "n_train": len(train_rows),
        "n_val": len(val_rows),
        "train_sha256": _sha256_file(train_path),
        "val_sha256": _sha256_file(val_path),
        "n_features": len(feat_names),
        "n_tfidf_features": len(feat_names) - len(STRUCTURAL_FEATURE_NAMES),
        "n_structural_features": len(STRUCTURAL_FEATURE_NAMES),
        "structural_feature_names": list(STRUCTURAL_FEATURE_NAMES),
        "length_features_present": False,
        "negation_window": featurizer.negation_window,
        "per_label_training": training_log,
        "val_metrics": thresholds_bundle["val_metrics"],
        "created": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
    }
    (model_dir / "feature_meta.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8"
    )
    return meta


def main() -> None:
    parser = argparse.ArgumentParser(description="Train UnTrap Track A LightGBM classifiers")
    parser.add_argument("--processed-dir", type=Path, default=DEFAULT_PROCESSED_DIR)
    parser.add_argument("--model-dir", type=Path, default=DEFAULT_MODEL_DIR)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    summary = train_and_save_all(
        processed_dir=args.processed_dir,
        model_dir=args.model_dir,
        seed=args.seed,
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
