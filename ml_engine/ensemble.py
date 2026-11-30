"""Val-only ensemble of Track A (LightGBM) and Track B (ONNX transformer).

Run:  python -m ml_engine.ensemble        -> writes artifacts/model/ensemble_config.json

One global weight w (probs = w * lightgbm + (1 - w) * transformer) and per-label thresholds are
chosen on val only. The scorer with the best val macro F1 among lightgbm / transformer / ensemble
is recorded as the final scorer. The test split is never read here.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from sklearn.metrics import f1_score

from data_pipeline.schema import LABELS

ROOT = Path(__file__).resolve().parent.parent
VAL_PATH = ROOT / "data" / "processed" / "val.jsonl"
CONFIG_PATH = ROOT / "artifacts" / "model" / "ensemble_config.json"
GRID = np.round(np.arange(0.10, 0.951, 0.01), 2)


def load_split(path: Path) -> tuple[list[str], np.ndarray, np.ndarray]:
    rows = [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    texts = [r["text"] for r in rows]
    y = np.array([[int(r["labels"][lbl]) for lbl in LABELS] for r in rows], dtype=np.int32)
    hn = np.array([bool(r.get("is_hard_negative")) or bool(r.get("is_negated_safe")) for r in rows])
    return texts, y, hn


def tune(probs: np.ndarray, y: np.ndarray, hn: np.ndarray, max_fpr: float = 0.05) -> dict[str, float]:
    """Per-label F1-maximising thresholds with hard-negative FPR <= max_fpr (per label and jointly)."""
    thr: dict[str, float] = {}
    for k, lbl in enumerate(LABELS):
        best = (-1.0, 0.5)
        for t in GRID:
            pred = probs[:, k] >= t
            if hn.any() and pred[hn].mean() > max_fpr:
                continue
            f1 = f1_score(y[:, k], pred, zero_division=0)
            if f1 > best[0] + 1e-12:
                best = (f1, float(t))
        thr[lbl] = best[1]
    for _ in range(200):  # joint constraint: any label firing on a hard negative counts once
        pred = np.column_stack([probs[:, k] >= thr[lbl] for k, lbl in enumerate(LABELS)])
        if not hn.any() or pred[hn].any(axis=1).mean() <= max_fpr:
            break
        k = int(np.argmax(pred[hn].sum(axis=0)))
        thr[LABELS[k]] = round(min(0.95, thr[LABELS[k]] + 0.01), 2)
    return thr


def macro_f1(probs: np.ndarray, y: np.ndarray, thr: dict[str, float]) -> float:
    return float(np.mean([f1_score(y[:, k], probs[:, k] >= thr[lbl], zero_division=0) for k, lbl in enumerate(LABELS)]))


def fit() -> dict[str, object]:
    from ml_engine.predict import UnTrapPredictor
    from ml_engine.transformer import OnnxClauseTransformer

    texts, y, hn = load_split(VAL_PATH)
    p_lgb, _ = UnTrapPredictor().predict_proba_matrix(texts)
    tr = OnnxClauseTransformer()
    p_tr = tr.predict_proba(texts)

    candidates: dict[str, dict[str, object]] = {}
    for name, probs, w in (("lightgbm", p_lgb, 1.0), ("transformer", p_tr, 0.0)):
        thr = tune(probs, y, hn)
        candidates[name] = {"w": w, "thresholds": thr, "val_macro_f1": round(macro_f1(probs, y, thr), 4)}
    best_ens = None
    for w in np.round(np.arange(0.0, 1.001, 0.1), 1):
        probs = w * p_lgb + (1 - w) * p_tr
        thr = tune(probs, y, hn)
        score = macro_f1(probs, y, thr)
        if best_ens is None or score > best_ens["val_macro_f1"]:
            best_ens = {"w": float(w), "thresholds": thr, "val_macro_f1": round(score, 4)}
    candidates["ensemble"] = best_ens  # type: ignore[assignment]

    scorer = max(candidates, key=lambda n: candidates[n]["val_macro_f1"])  # type: ignore[arg-type,return-value]
    cfg = {
        "chosen_on": "val",
        "scorer": scorer,
        "w_lightgbm": candidates[scorer]["w"],
        "thresholds": candidates[scorer]["thresholds"],
        "candidates": candidates,
        "transformer_model_id": tr.model_id,
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    return cfg


if __name__ == "__main__":
    out = fit()
    print(json.dumps({k: out[k] for k in ("scorer", "w_lightgbm")}, indent=2))
    for name, c in out["candidates"].items():  # type: ignore[union-attr]
        print(f"{name:12s} val macro F1 = {c['val_macro_f1']:.4f}  (w_lightgbm={c['w']})")
