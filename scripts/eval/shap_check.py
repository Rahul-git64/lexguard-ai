"""Verify exact TreeSHAP local accuracy across every held-out test row -> reports/shap_check.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data_pipeline.schema import LABELS, ClauseRow  # noqa: E402
from ml_engine.predict import UnTrapPredictor  # noqa: E402

PROCESSED_DIR = ROOT / "data" / "processed"
MODEL_DIR = ROOT / "artifacts" / "model"
OUT_REPORT = ROOT / "reports" / "shap_check.json"


def compute_shap_check_report(
    processed_dir: Path = PROCESSED_DIR,
    model_dir: Path = MODEL_DIR,
) -> dict[str, object]:
    """Compute max |base_value + sum(shap) - raw_margin| across all test rows and all 4 labels."""
    test_rows = [
        ClauseRow.model_validate_json(ln)
        for ln in (processed_dir / "test.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    predictor = UnTrapPredictor(model_dir=model_dir)
    _, X_test = predictor.predict_proba_matrix([r.text for r in test_rows])

    max_err = 0.0
    per_label_max: dict[str, float] = {}
    for lbl in LABELS:
        _, _, _, add_errs = predictor.explainer.raw_shap_batch(X_test, lbl)
        lbl_max = float(add_errs.max()) if len(add_errs) > 0 else 0.0
        per_label_max[lbl] = lbl_max
        max_err = max(max_err, lbl_max)

    return {
        "n_checked": len(test_rows),
        "labels_checked": list(LABELS),
        "max_additivity_error": max_err,
        "per_label_max_additivity_error": per_label_max,
    }


def main() -> None:
    report = compute_shap_check_report()
    OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    OUT_REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
