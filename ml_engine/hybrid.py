"""Predictor used by the API: Track A alone, or the val-chosen blend with the transformer if present.

TreeSHAP explanations always come from the LightGBM component.
"""

from __future__ import annotations

import json

import numpy as np
import scipy.sparse as sp

from ml_engine.ensemble import CONFIG_PATH
from ml_engine.predict import UnTrapPredictor
from ml_engine import transformer as tmod


class HybridPredictor(UnTrapPredictor):
    def __init__(self) -> None:
        super().__init__()
        self.scorer = "lightgbm"
        self.w = 1.0
        self.tr = None
        if CONFIG_PATH.exists() and tmod.available():
            cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            self.scorer = str(cfg["scorer"])
            self.w = float(cfg["w_lightgbm"])
            if self.scorer != "lightgbm":
                self.tr = tmod.OnnxClauseTransformer(verify=False)
                self.thresholds = {k: float(v) for k, v in cfg["thresholds"].items()}

    @property
    def description(self) -> str:
        if self.tr is None:
            return "Track A: LightGBM + exact TreeSHAP (CPU)"
        if self.scorer == "transformer":
            return f"Track B: {self.tr.model_id} INT8 (CPU); TreeSHAP shown from LightGBM"
        return f"Ensemble: {self.w:.1f} x LightGBM + {1 - self.w:.1f} x {self.tr.model_id} INT8 (CPU)"

    def predict_proba_matrix(self, texts: list[str]) -> tuple[np.ndarray, sp.csr_matrix]:
        p_lgb, X = super().predict_proba_matrix(texts)
        if self.tr is None:
            return p_lgb, X
        return self.w * p_lgb + (1.0 - self.w) * self.tr.predict_proba(texts), X
