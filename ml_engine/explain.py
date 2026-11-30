"""Exact TreeSHAP log-odds feature attribution and readable token mapping."""

from __future__ import annotations

import warnings
from dataclasses import dataclass

import lightgbm as lgb
import numpy as np
import scipy.sparse as sp
import shap

from ml_engine.features import readable_feature_name


@dataclass(frozen=True)
class ShapToken:
    """Single human-readable SHAP attribution entry for a clause."""

    token: str
    raw_feature: str
    weight: float

    def to_dict(self) -> dict[str, str | float]:
        return {
            "token": self.token,
            "raw_feature": self.raw_feature,
            "weight": round(self.weight, 4),
        }


@dataclass(frozen=True)
class ShapResult:
    """Exact TreeSHAP decomposition for one clause and one binary label."""

    label: str
    base_value: float
    raw_margin: float
    additivity_error: float
    top_tokens: list[ShapToken]


class TreeShapExplainer:
    """Pre-warmed exact TreeSHAP explainers over the 4 LightGBM boosters."""

    def __init__(self, boosters: dict[str, lgb.Booster], feature_names: list[str]) -> None:
        self.boosters = boosters
        self.feature_names = feature_names
        self.explainers: dict[str, shap.TreeExplainer] = {
            lbl: shap.TreeExplainer(booster) for lbl, booster in boosters.items()
        }

    def raw_shap_batch(
        self, X: sp.csr_matrix, label: str
    ) -> tuple[float, np.ndarray, np.ndarray, np.ndarray]:
        """Return (base_value, shap_matrix [N, M], raw_margins [N], additivity_errors [N])."""
        booster = self.boosters[label]
        explainer = self.explainers[label]

        X_dense = X.toarray() if sp.issparse(X) else np.asarray(X, dtype=np.float32)
        raw_margins = np.asarray(booster.predict(X_dense, raw_score=True, num_threads=1), dtype=np.float64)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="LightGBM binary classifier with TreeExplainer")
            sv = explainer.shap_values(X_dense, check_additivity=False)
        ev = explainer.expected_value

        if isinstance(sv, list):
            chosen_sv = sv[1] if len(sv) > 1 else sv[0]
            shap_mat = (
                chosen_sv.toarray().astype(np.float64)
                if sp.issparse(chosen_sv)
                else np.asarray(chosen_sv, dtype=np.float64)
            )
        elif sp.issparse(sv):
            shap_mat = sv.toarray().astype(np.float64)
        else:
            arr = np.asarray(sv, dtype=np.float64)
            shap_mat = arr[:, :, 1] if arr.ndim == 3 and arr.shape[2] == 2 else arr

        if isinstance(ev, list | np.ndarray):
            ev_arr = np.asarray(ev, dtype=np.float64).ravel()
            base_val = float(ev_arr[1] if len(ev_arr) > 1 else ev_arr[0])
        else:
            base_val = float(ev)

        reconstructed = base_val + shap_mat.sum(axis=1)
        add_errors = np.abs(reconstructed - raw_margins)
        return base_val, shap_mat, raw_margins, add_errors

    def explain_row(
        self,
        X_row: sp.csr_matrix,
        label: str,
        top_k: int = 6,
        positive_only: bool = False,
    ) -> ShapResult:
        """Compute exact TreeSHAP attributions for a 1-row CSR feature vector."""
        if X_row.shape[0] != 1:
            raise ValueError(f"explain_row expects a single-row matrix, got shape {X_row.shape}")

        base_val, shap_mat, margins, add_errs = self.raw_shap_batch(X_row, label)
        shap_vec = shap_mat[0]
        active_indices = set(X_row.indices.tolist())

        candidates: list[tuple[int, float]] = []
        for idx in active_indices:
            w = float(shap_vec[idx])
            if positive_only and w <= 0.0:
                continue
            if abs(w) < 1e-6:
                continue
            candidates.append((idx, w))

        # Fall back to all features if no active features matched positive_only filter
        if not candidates:
            for idx in active_indices:
                w = float(shap_vec[idx])
                if abs(w) >= 1e-6:
                    candidates.append((idx, w))

        if positive_only:
            candidates.sort(key=lambda item: item[1], reverse=True)
        else:
            candidates.sort(key=lambda item: abs(item[1]), reverse=True)

        seen_readable: set[str] = set()
        tokens: list[ShapToken] = []
        for idx, weight in candidates:
            raw_feat = self.feature_names[idx]
            readable = readable_feature_name(raw_feat)
            if readable in seen_readable:
                continue
            seen_readable.add(readable)
            tokens.append(ShapToken(token=readable, raw_feature=raw_feat, weight=weight))
            if len(tokens) >= top_k:
                break

        return ShapResult(
            label=label,
            base_value=base_val,
            raw_margin=float(margins[0]),
            additivity_error=float(add_errs[0]),
            top_tokens=tokens,
        )
