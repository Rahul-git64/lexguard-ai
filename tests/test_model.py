"""Unit tests for serialized LightGBM artifacts, val-only thresholds, grades, and TreeSHAP."""

from __future__ import annotations

from pathlib import Path

from data_pipeline.schema import LABELS
from ml_engine.predict import GRADE_ORDER, UnTrapPredictor, probabilities_to_grade_and_score
from ml_engine.thresholds import load_thresholds


def test_serialized_model_artifacts_load_cleanly(repo_root: Path) -> None:
    """All 4 LightGBM boosters, featurizer, and thresholds load offline from artifacts/model/."""
    model_dir = repo_root / "artifacts" / "model"
    predictor = UnTrapPredictor(model_dir=model_dir)

    assert set(predictor.boosters.keys()) == set(LABELS)
    for lbl, booster in predictor.boosters.items():
        assert booster.num_trees() >= 20, f"{lbl} booster has < 20 trees"
    assert len(predictor.feature_names) > 100


def test_thresholds_metadata_proves_val_only_tuning(repo_root: Path) -> None:
    """thresholds.json records `tuned_on == 'val'` and valid [0.15, 0.95] thresholds."""
    bundle = load_thresholds(repo_root / "artifacts" / "model" / "thresholds.json")
    assert bundle["tuned_on"] == "val"
    thresholds = bundle["thresholds"]
    assert isinstance(thresholds, dict)
    assert set(thresholds.keys()) == set(LABELS)
    for lbl, tau in thresholds.items():
        assert 0.15 <= float(tau) <= 0.95, f"Out-of-range threshold for {lbl}: {tau}"


def test_grades_are_monotonic_and_borderline_maps_to_c() -> None:
    """Severity grades are strictly non-decreasing with probability; [0.40, 0.75) maps to Grade C."""
    prev_rank = -1
    prev_score = -1.0
    for p in (0.02, 0.19, 0.20, 0.39, 0.40, 0.55, 0.74, 0.75, 0.87, 0.88, 0.98):
        probs = {
            "auto_renewal_trap": p,
            "data_selling": 0.05,
            "forced_arbitration": 0.02,
            "hidden_non_refundable_deposit": 0.03,
        }
        grade, score = probabilities_to_grade_and_score(probs)
        rank = GRADE_ORDER[grade]
        assert rank >= prev_rank, f"Non-monotonic grade jump at p={p}: {grade}"
        assert score >= prev_score, f"Non-monotonic score drop at p={p}: {score}"
        if 0.40 <= p < 0.75:
            assert grade == "C", f"Borderline p={p} must map to Grade C, got {grade}"
        prev_rank = rank
        prev_score = score


def test_treeshap_exact_additivity_on_five_clauses(repo_root: Path) -> None:
    """Exact TreeSHAP satisfies |base_value + sum(shap) - raw_margin| <= 1e-9 across 5 rows."""
    predictor = UnTrapPredictor(model_dir=repo_root / "artifacts" / "model")
    clauses = [
        "Your 7-day trial silently converts into a recurring INR 2,499 UPI AutoPay subscription.",
        "We sell your KYC profile and contact directory to third-party advertising brokers.",
        "All disputes shall be decided by a sole arbitrator appointed unilaterally by the Company.",
        "Two months rent from the INR 1,00,000 security deposit is non-refundable for painting.",
        "We never sell personal data to third-party brokers and never register UPI AutoPay mandates.",
    ]
    _, X = predictor.predict_proba_matrix(clauses)
    for row_idx in range(len(clauses)):
        for lbl in LABELS:
            res = predictor.explainer.explain_row(X[row_idx], lbl, top_k=5)
            assert res.additivity_error <= 1e-9, (
                f"SHAP additivity error {res.additivity_error} > 1e-9 on row {row_idx}, {lbl}"
            )


def test_predatory_vs_negated_contrast_predictions(repo_root: Path) -> None:
    """Predatory unilateral arbitration triggers forced_arbitration while negated safe clears."""
    predictor = UnTrapPredictor(model_dir=repo_root / "artifacts" / "model")

    trap = (
        "Any dispute shall be referred exclusively to a sole arbitrator appointed unilaterally "
        "by the Lender's corporate office, waiving Consumer Commission jurisdiction."
    )
    safe = (
        "Neither party may unilaterally appoint a sole arbitrator; borrowers retain unimpaired "
        "access to District Consumer Commissions and voluntary mutual mediation."
    )

    trap_verdict = predictor.predict_clause(trap, include_shap=True)
    safe_verdict = predictor.predict_clause(safe, include_shap=True)

    assert "forced_arbitration" in trap_verdict["labels"]  # type: ignore[operator]
    assert trap_verdict["labels"] != safe_verdict["labels"]
    assert safe_verdict["labels"] == []
    assert GRADE_ORDER[str(trap_verdict["grade"])] > GRADE_ORDER[str(safe_verdict["grade"])]
