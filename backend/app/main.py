"""FastAPI entrypoint for UnTrap (local demo: guardrails -> LightGBM + TreeSHAP -> statute grounding)."""

from __future__ import annotations

import re
import time
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.app import legal
from backend.app.guardrails import core as guardrails

APP_VERSION = "0.1.0"
STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(
    title="UnTrap API",
    description="Local-first detection and statutory grounding of predatory clauses under Indian law.",
    version=APP_VERSION,
)


@app.get("/api/v1/health")
def health_check() -> dict[str, str]:
    """Return service health and API version."""
    return {"status": "ok", "version": APP_VERSION}


@lru_cache(maxsize=1)
def _predictor():
    from ml_engine.predict import UnTrapPredictor

    return UnTrapPredictor()


_SPLIT = re.compile(r"(?<!\bRs)(?<!\bNo)(?<!\bSec)(?<![A-Z])\.\s+(?=[A-Z(\"'])|;\s+(?=[A-Z])|\n+")


def split_clauses(text: str) -> list[str]:
    parts = [p.strip(" \t-•*") for p in _SPLIT.split(text)]
    return [p for p in parts if len(p) >= 20]


class ScanRequest(BaseModel):
    text: str = Field(min_length=1, max_length=50_000)


@app.post("/api/v1/scan")
def scan(req: ScanRequest) -> dict[str, object]:
    t0 = time.perf_counter()
    gate = guardrails.check(req.text)
    if not gate["passed"]:
        return {"status": "REFUSED", "guardrail": gate, "total_ms": round((time.perf_counter() - t0) * 1000, 2)}

    clauses = split_clauses(req.text) or [req.text.strip()]
    t1 = time.perf_counter()
    doc = _predictor().predict_document(clauses, include_shap=True)
    ml_ms = (time.perf_counter() - t1) * 1000
    for fc in doc["flagged_clauses"]:
        fc["statutes"] = legal.ground(fc["labels"], fc["text"])
    return {
        "status": "SCORED",
        "guardrail": gate,
        "n_clauses": len(clauses),
        **doc,
        "model": "Track A: LightGBM + exact TreeSHAP (CPU)",
        "disclaimer": "Informational only, not legal advice. Statute summaries pending human verification.",
        "ml_ms": round(ml_ms, 2),
        "total_ms": round((time.perf_counter() - t0) * 1000, 2),
    }


@app.on_event("startup")
def _warm_up() -> None:
    """Load the model and SHAP explainer once at startup so the first request is fast."""
    _predictor().predict_document(
        ["The subscription renews automatically each month until cancelled."], include_shap=True
    )


if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")
