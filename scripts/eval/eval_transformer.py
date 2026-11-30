"""Track B test-split evaluation -> reports/eval_transformer.json (schema: gates/REPORT_SCHEMAS.md).

Scores LightGBM, the INT8 ONNX transformer and the val-chosen final scorer side by side on the
held-out test split, with thresholds tuned on val only (artifacts/model/thresholds.json for
LightGBM, artifacts/model/ensemble_config.json for the transformer and the final scorer).
Also times INT8 CPU inference (10 warm-up + 100 timed single val clauses) and reports the INT8
val macro F1 drop from artifacts/transformer/MANIFEST.json plus a local INT8 re-score on val.

Exits cleanly (code 0, no report written) when artifacts/transformer/ is missing.
"""

from __future__ import annotations

import json
import platform
import random
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data_pipeline.schema import LABELS, ClauseRow  # noqa: E402
from ml_engine import transformer as tmod  # noqa: E402
from ml_engine.ensemble import CONFIG_PATH  # noqa: E402
from scripts.eval.eval_challenge import (  # noqa: E402
    _binarize,
    _macro_f1,
    _per_label_f1,
    bootstrap_ci,
)

PROCESSED_DIR = ROOT / "data" / "processed"
OUT_REPORT = ROOT / "reports" / "eval_transformer.json"
SEED = 42
N_WARMUP = 10
N_TIMED = 100


def _load(path: Path) -> list[ClauseRow]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [ClauseRow.model_validate_json(ln) for ln in lines if ln.strip()]


def _y(rows: list[ClauseRow]) -> np.ndarray:
    return np.array([[r.labels[lbl] for lbl in LABELS] for r in rows], dtype=np.int32)


def _latency(tr: tmod.OnnxClauseTransformer, val_texts: list[str]) -> dict[str, float]:
    rng = random.Random(SEED)
    pool = rng.sample(val_texts, k=min(len(val_texts), N_WARMUP + N_TIMED))
    for t in pool[:N_WARMUP]:
        tr.predict_proba([t])
    times = []
    for t in pool[N_WARMUP : N_WARMUP + N_TIMED]:
        t0 = time.perf_counter()
        tr.predict_proba([t])
        times.append((time.perf_counter() - t0) * 1000)
    arr = np.array(times)
    return {
        "mean": round(float(arr.mean()), 2),
        "p50": round(float(np.percentile(arr, 50)), 2),
        "p95": round(float(np.percentile(arr, 95)), 2),
        "n_timed": len(times),
        "warmup_runs": N_WARMUP,
    }


def compute_report() -> dict[str, object] | None:
    if not tmod.available():
        print(f"{tmod.DEFAULT_DIR} is missing (need MANIFEST.json + model_int8.onnx); skipping Track B eval.")
        return None
    if not CONFIG_PATH.exists():
        print(f"{CONFIG_PATH} is missing; run `python -m ml_engine.ensemble` first (val-only selection).")
        return None

    from ml_engine.hybrid import HybridPredictor
    from ml_engine.predict import UnTrapPredictor

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    if cfg.get("chosen_on") != "val":
        raise SystemExit(f"ensemble_config.json chosen_on={cfg.get('chosen_on')!r}, expected 'val'")

    tr = tmod.OnnxClauseTransformer(verify=True)
    lgb = UnTrapPredictor()
    final = HybridPredictor()

    val_rows = _load(PROCESSED_DIR / "val.jsonl")
    test_rows = _load(PROCESSED_DIR / "test.jsonl")
    val_texts = [r.text for r in val_rows]
    test_texts = [r.text for r in test_rows]
    y_val, y_test = _y(val_rows), _y(test_rows)
    hn_test = np.array([r.is_hard_negative for r in test_rows], dtype=bool)

    tr_thr = cfg["candidates"]["transformer"]["thresholds"]

    # Test split: each scorer with its own val-tuned thresholds.
    p_lgb_test, _ = lgb.predict_proba_matrix(test_texts)
    p_tr_test = tr.predict_proba(test_texts)
    p_final_test, _ = final.predict_proba_matrix(test_texts)
    pred_lgb = _binarize(p_lgb_test, lgb.thresholds)
    pred_tr = _binarize(p_tr_test, tr_thr)
    pred_final = _binarize(p_final_test, final.thresholds)

    # Local INT8 re-score on val vs the FP32 val macro F1 recorded in Colab.
    int8_val_local = _macro_f1(y_val, _binarize(tr.predict_proba(val_texts), tr_thr))
    fp32_val = tr.manifest.get("fp32_val_macro_f1")
    drop_manifest = tr.manifest.get("int8_val_f1_drop")
    if drop_manifest is None and fp32_val is not None and tr.manifest.get("int8_val_macro_f1") is not None:
        drop_manifest = float(fp32_val) - float(tr.manifest["int8_val_macro_f1"])

    return {
        "split_evaluated": "test",
        "n_test": len(test_rows),
        "transformer": {
            "model_id": tr.model_id,
            "onnx_sha256": tr.manifest.get("onnx_sha256"),
            "thresholds_tuned_on": str(tr.manifest.get("thresholds_tuned_on", cfg["chosen_on"])),
            "int8_val_f1_drop": None if drop_manifest is None else round(float(drop_manifest), 4),
            "int8_val_macro_f1_local": round(int8_val_local, 4),
            "int8_val_f1_drop_local": None
            if fp32_val is None
            else round(float(fp32_val) - int8_val_local, 4),
            "quantization_mode": tr.manifest.get("quantization_mode"),
            "cpu": platform.processor(),
            "cpu_int8_ms": _latency(tr, val_texts),
            "macro_f1": round(_macro_f1(y_test, pred_tr), 4),
            "per_label_f1": _per_label_f1(y_test, pred_tr),
        },
        "lightgbm": {
            "macro_f1": round(_macro_f1(y_test, pred_lgb), 4),
            "per_label_f1": _per_label_f1(y_test, pred_lgb),
        },
        "final": {
            "scorer": final.scorer,
            "w_lightgbm": final.w,
            "chosen_on": cfg["chosen_on"],
            "macro_f1": round(_macro_f1(y_test, pred_final), 4),
            "per_label_f1": _per_label_f1(y_test, pred_final),
            "hard_negative_fpr_test": round(float(pred_final[hn_test].any(axis=1).mean()), 4)
            if hn_test.any()
            else 0.0,
            "hard_negative_n_test": int(hn_test.sum()),
            "bootstrap_macro_f1_ci95": bootstrap_ci(y_test, pred_final),
        },
    }


def main() -> None:
    report = compute_report()
    if report is None:
        return
    OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    OUT_REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
