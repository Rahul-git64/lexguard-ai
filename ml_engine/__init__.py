"""UnTrap ML and exact TreeSHAP engine package."""

from ml_engine.explain import ShapResult, ShapToken, TreeShapExplainer
from ml_engine.features import (
    STRUCTURAL_FEATURE_NAMES,
    ClauseFeaturizer,
    apply_negation_scope,
    has_length_proxy_features,
    readable_feature_name,
)
from ml_engine.predict import GRADE_ORDER, UnTrapPredictor, probabilities_to_grade_and_score

__all__ = [
    "ClauseFeaturizer",
    "GRADE_ORDER",
    "STRUCTURAL_FEATURE_NAMES",
    "ShapResult",
    "ShapToken",
    "TreeShapExplainer",
    "UnTrapPredictor",
    "apply_negation_scope",
    "has_length_proxy_features",
    "probabilities_to_grade_and_score",
    "readable_feature_name",
]
