"""FastAPI entrypoint for UnTrap (local demo: guardrails -> LightGBM + TreeSHAP -> statute grounding)."""

from __future__ import annotations

import logging
import os
import re
import time
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.app import legal
from backend.app.guardrails import core as guardrails

# "untrap.*" loggers (chat: intent, mode, provider, error kind, timing; never text) go to the console.
# uvicorn configures only its own loggers, so without this the INFO lines would be invisible.
_untrap_log = logging.getLogger("untrap")
if not _untrap_log.handlers:
    _h = logging.StreamHandler()
    _h.setFormatter(logging.Formatter("%(levelname)s:     %(name)s: %(message)s"))
    _untrap_log.addHandler(_h)
    _untrap_log.setLevel(logging.INFO)
    _untrap_log.propagate = False

APP_VERSION = "0.1.0"
STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(
    title="UnTrap API",
    description="Local-first detection and statutory grounding of predatory clauses under Indian law.",
    version=APP_VERSION,
)

# CORS: the Next.js dev server plus any origins in LEXGUARD_ALLOWED_ORIGINS (comma-separated).
_ORIGINS = ["http://localhost:3000"] + [
    o.strip() for o in os.environ.get("LEXGUARD_ALLOWED_ORIGINS", "").split(",") if o.strip()
]
app.add_middleware(
    CORSMiddleware, allow_origins=_ORIGINS, allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["*"]
)


@app.get("/api/v1/health")
def health_check() -> dict[str, str]:
    """Return service health and API version."""
    return {"status": "ok", "version": APP_VERSION}


@lru_cache(maxsize=1)
def _predictor():
    from ml_engine.hybrid import HybridPredictor

    return HybridPredictor()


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
        "model": _predictor().description,
        "disclaimer": "Informational only, not legal advice. Statute summaries pending human verification.",
        "ml_ms": round(ml_ms, 2),
        "total_ms": round((time.perf_counter() - t0) * 1000, 2),
    }


class AnalyzeRequest(BaseModel):
    text: str | None = Field(default=None, max_length=200_000)
    filename: str | None = None
    file_b64: str | None = None
    use_llm: bool = True


@app.get("/api/v1/llm-status")
def llm_status() -> dict[str, object]:
    from backend.app import lexguard

    model = lexguard.pick_model()
    return {"available": model is not None, "model": model}


@app.post("/api/v1/analyze")
def analyze(req: AnalyzeRequest) -> dict[str, object]:
    from backend.app import lexguard

    t0 = time.perf_counter()
    source: dict[str, object] = {"source": "pasted text", "pages": 1, "ocr": False}
    text = req.text or ""
    if req.file_b64 and req.filename:
        try:
            text, source = lexguard.extract_text(req.filename, req.file_b64)
        except Exception as exc:  # noqa: BLE001
            return {"status": "ERROR", "message": str(exc)}
    text = text.strip()
    if len(text) < 20:
        return {"status": "ERROR", "message": "No readable text was found. Try pasting the text instead."}
    gate = guardrails.check(text)
    if not gate["passed"]:
        return {"status": "REFUSED", "guardrail": gate, "source": source}
    out = lexguard.analyze(text, _predictor(), split_clauses, use_llm=req.use_llm, from_file=bool(req.file_b64))
    out.update({"source": source, "chars": len(text), "model": _predictor().description,
                "total_ms": round((time.perf_counter() - t0) * 1000, 1),
                "disclaimer": "Informational only, not legal advice."})
    return out


from backend.app.api.v2 import router as v2_router  # noqa: E402

app.include_router(v2_router)


_SAFE_LOC = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,40}")


def _safe_validation_errors(errors: list) -> list[dict]:
    """Where and what is wrong, never the value that was sent: no `input`, no `ctx`, no free-text message that could
    quote it, and no unexpected key names (a key can itself carry personal text)."""
    out = []
    for e in errors:
        kind = str(e.get("type", ""))
        loc = [x if isinstance(x, int) or _SAFE_LOC.fullmatch(str(x)) else "<field>" for x in e.get("loc", [])]
        if kind == "extra_forbidden" and loc:
            loc[-1] = "<extra>"
        msg = str(e.get("msg", ""))
        if kind in ("value_error", "assertion_error", "json_invalid", "union_tag_invalid"):
            msg = "Invalid value"  # these messages can repeat what was sent
        out.append({"loc": loc, "type": kind, "msg": msg})
    return out


@app.exception_handler(RequestValidationError)
async def _validation_error(request: Request, exc: RequestValidationError):  # noqa: ANN202
    """Requests carry contracts, chat text and personal details: 422 errors never echo them (all routes)."""
    return JSONResponse(status_code=422, content={"detail": _safe_validation_errors(exc.errors())})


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
        return FileResponse(STATIC_DIR / "lexguard.html")

    @app.get("/classic", include_in_schema=False)
    def classic() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")
