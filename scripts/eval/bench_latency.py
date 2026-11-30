"""Warm 100-clause local CPU inference and TreeSHAP latency benchmark -> reports/latency.json."""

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
from ml_engine.predict import UnTrapPredictor  # noqa: E402

PROCESSED_DIR = ROOT / "data" / "processed"
MODEL_DIR = ROOT / "artifacts" / "model"
OUT_REPORT = ROOT / "reports" / "latency.json"
SEED = 42


def _stats_ms(samples: list[float]) -> dict[str, float]:
    arr = np.asarray(samples, dtype=np.float64)
    return {
        "mean": round(float(arr.mean()), 3),
        "p50": round(float(np.percentile(arr, 50)), 3),
        "p95": round(float(np.percentile(arr, 95)), 3),
    }


def run_latency_benchmark(
    processed_dir: Path = PROCESSED_DIR,
    model_dir: Path = MODEL_DIR,
    n_clauses: int = 100,
    warmup_runs: int = 10,
) -> dict[str, object]:
    """Benchmark single-clause LightGBM inference and LightGBM + exact TreeSHAP across 4 labels."""
    val_rows = [
        ClauseRow.model_validate_json(ln)
        for ln in (processed_dir / "val.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    rng = random.Random(SEED)
    sampled = rng.sample(val_rows, k=min(n_clauses, len(val_rows)))
    clauses = [r.text for r in sampled]

    predictor = UnTrapPredictor(model_dir=model_dir)

    # Warm-up passes for both paths
    for i in range(warmup_runs):
        txt = clauses[i % len(clauses)]
        predictor.predict_clause(txt, include_shap=False)
        _, x_warm = predictor.predict_proba_matrix([txt])
        for lbl in LABELS:
            predictor.explainer.explain_row(x_warm[0], lbl, top_k=5)

    predict_times_ms: list[float] = []
    for txt in clauses:
        t0 = time.perf_counter()
        predictor.predict_clause(txt, include_shap=False)
        predict_times_ms.append((time.perf_counter() - t0) * 1000.0)

    predict_shap_times_ms: list[float] = []
    for txt in clauses:
        t0 = time.perf_counter()
        probs_mat, x_row = predictor.predict_proba_matrix([txt])
        # Compute exact TreeSHAP across all 4 labels so benchmark never understates flagged latency
        for lbl in LABELS:
            predictor.explainer.explain_row(x_row[0], lbl, top_k=5)
        _ = probs_mat[0]
        predict_shap_times_ms.append((time.perf_counter() - t0) * 1000.0)

    cpu_desc = platform.processor() or platform.machine() or "CPU"
    return {
        "n_clauses": len(clauses),
        "warmup_runs": warmup_runs,
        "cpu": cpu_desc,
        "predict_ms": _stats_ms(predict_times_ms),
        "predict_shap_ms": _stats_ms(predict_shap_times_ms),
    }


def main() -> None:
    report = run_latency_benchmark()
    OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    OUT_REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
