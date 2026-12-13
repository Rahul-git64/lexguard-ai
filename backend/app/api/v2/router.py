"""`/api/v2` router: contract-first skeleton (CC-2).

`/analyze`, `/health`, `/config`, `/knowledge/clause-types`, `/findings/guidance` (CC-4), `/cases/*` (CC-5),
`/draft` (CC-7) and `/chat`, `/chat/stream` (CC-6) are real. The two stub draft types return clearly-marked
sample data with `"stub": true`.
"""

from __future__ import annotations

import os
import time
from collections import deque

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, StreamingResponse

from backend.app.api.v2 import mapping
from backend.app.api.v2.models import (
    AnalyzeRequest,
    CaseDetail,
    CaseSearchRequest,
    CaseSearchResponse,
    ChatRequest,
    ChatResponse,
    ClauseType,
    Config,
    DraftRequest,
    DraftResponse,
    Guidance,
    GuidanceRequest,
    Health,
    Refusal,
    Report,
)
from backend.app.v2.plain_summary import build_summary

API_VERSION = "2.0.0-draft.5"
MAX_TEXT_CHARS = 200_000
_NO_TEXT_MSG = "No readable text was found in the file. Try pasting the text instead."
DRAFT_TYPES = ["grievance_officer_complaint", "legal_notice", "consumer_complaint", "negotiation_email",
               "fair_clause"]

router = APIRouter(prefix="/api/v2")


# --------------------------------------------------------------------------- helpers
def _refusal(reason: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=422, content=Refusal(reason=reason, message=message).model_dump())  # type: ignore[arg-type]


def _local_llm_model() -> str | None:
    from backend.app.v2 import llm

    return llm.local_model()


# per-IP limit on /chat (DESIGN: cost and abuse); counters only, no content
_hits: dict[str, deque[float]] = {}


def _rate_limited(request: Request) -> bool:
    limit = int(os.environ.get("UNTRAP_CHAT_RATE_PER_MIN") or 20)
    if limit <= 0:
        return False
    ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    q = _hits.setdefault(ip, deque())
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= limit:
        return True
    q.append(now)
    if len(_hits) > 10_000:
        _hits.clear()
    return False


_RATE_MSG = {"detail": "Too many questions in a minute. Please wait a little and try again."}


def _predictor():
    from backend.app.main import _predictor as get

    return get()


def _kg_status() -> str:
    try:
        from backend.app.kg.load import get_graph

        get_graph()
        return "ok"
    except Exception:  # noqa: BLE001
        return "unavailable"


# --------------------------------------------------------------------------- real endpoints
@router.get("/health", response_model=Health)
def health() -> dict[str, object]:
    try:
        _predictor()
        classifier = "ok"
    except Exception:  # noqa: BLE001
        classifier = "unavailable"
    from backend.app.v2 import case_search, llm

    case_library, case_dense = case_search.status()
    components_kg = _kg_status()
    components = {
        "classifier": classifier,
        "knowledge_graph": components_kg,
        "case_library": case_library,
        "case_dense": case_dense,
        "chat": "ok" if components_kg == "ok" else "unavailable",
        "drafter": "ok" if components_kg == "ok" else "unavailable",
        "llm_local": "ok" if _local_llm_model() else "unavailable",
        "llm_api": "ok" if llm.api_provider() else "unavailable",
    }
    return {"status": "ok" if classifier == "ok" else "degraded", "components": components}


@router.get("/config", response_model=Config)
def config() -> dict[str, object]:
    return {
        "version": API_VERSION,
        "doc_types": ["consumer_online"],
        "llm_modes": _llm_modes(),
        "llm_api_provider": _api_provider_name(),
        "draft_types": DRAFT_TYPES,
        "draft_type_status": _draft_type_status(),
    }


def _llm_modes() -> list[str]:
    from backend.app.v2 import llm

    return llm.available_modes()


def _api_provider_name() -> str | None:
    from backend.app.v2 import llm

    return llm.api_provider_name() if llm.api_provider() else None


def _draft_type_status() -> dict[str, str]:
    from backend.app.v2.drafter import READY_TYPES, STUB_TYPES

    return {**{t: "ready" for t in READY_TYPES}, **{t: "stub" for t in STUB_TYPES}}


@router.get("/knowledge/clause-types", response_model=list[ClauseType], response_model_exclude_none=True)
def clause_types() -> list[dict[str, object]]:
    return mapping.clause_type_catalogue()


@router.post("/analyze", response_model=Report, response_model_exclude_none=True,
             responses={422: {"model": Refusal}})
def analyze(req: AnalyzeRequest):  # noqa: ANN201
    from backend.app import lexguard
    from backend.app.guardrails import core as guardrails
    from backend.app.main import split_clauses

    t0 = time.perf_counter()
    text = req.text or ""
    source: dict[str, object] = {"source": "pasted text", "pages": 1, "ocr": False}
    if req.file_b64:
        name = req.filename or ("document.pdf" if req.file_b64.startswith("JVBER") else "document.txt")
        try:
            text, source = lexguard.extract_text(name, req.file_b64)
        except Exception as exc:  # noqa: BLE001
            return _refusal("unreadable", f"The file could not be read: {exc}")
    text = text.strip()
    if not text:
        if req.file_b64:
            return _refusal("unreadable", _NO_TEXT_MSG)
        return _refusal("empty", "Paste some text or upload a file to analyse.")
    if req.file_b64 and len(text) < 20:
        return _refusal("unreadable", _NO_TEXT_MSG)
    if len(text) > MAX_TEXT_CHARS:
        return _refusal("too_long", f"The document is longer than {MAX_TEXT_CHARS:,} characters.")
    gate = guardrails.check(text)
    if not gate["passed"]:
        reason = "prompt_injection" if gate.get("stage") == 1 else "not_a_contract"
        return _refusal(reason, str(gate.get("reason", "This text was not analysed.")))

    use_llm = req.include_summary and req.llm_mode != "api"
    out = lexguard.analyze(text, _predictor(), split_clauses, use_llm=use_llm, from_file=bool(req.file_b64))

    clauses: list[str] = out["clauses"]  # type: ignore[assignment]
    ids = mapping.clause_ids(clauses)
    findings = [mapping.map_finding(f, clauses, ids) for f in out["findings"]]  # type: ignore[union-attr]

    llm: dict[str, object] = out["llm"]  # type: ignore[assignment]
    if not req.include_summary:
        summary: dict[str, object] = {"status": "skipped"}
    else:
        # The local model's words when it answered, else built from the findings (never a hosted model).
        local = ""
        if llm.get("available"):
            local = f"{llm.get('what_it_is', '')} {llm.get('summary', '')}".strip()
        parts = {"score": out["score"], "band": mapping.BAND[str(out["level"])], "findings": findings}
        summary = {"status": "ready", "text": local or build_summary(parts)}

    kind = str(source.get("source", ""))
    first_line = text.splitlines()[0].strip()[:80]
    return {
        "report_id": mapping.new_report_id(),
        "doc_type": "consumer_online",
        "score": int(out["score"]),  # type: ignore[call-overload]
        "band": mapping.BAND[str(out["level"])],
        "band_label": str(out["verdict"]),
        "summary": summary,
        "findings": findings,
        "questions": list(out["questions"]),  # type: ignore[call-overload]
        "document": {
            "title": req.filename or first_line,
            "clauses": [{"clause_id": i, "text": c} for i, c in zip(ids, clauses, strict=True)],
        },
        "meta": {
            "pages": int(source.get("pages", 1)),  # type: ignore[call-overload]
            "clauses": len(clauses),
            "elapsed_ms": round((time.perf_counter() - t0) * 1000),
            "input_kind": kind if kind in ("pdf", "image") else "text",
            "stub": False,
        },
        "disclaimer": mapping.DISCLAIMER,
    }


# --------------------------------------------------------------------------- KG + case endpoints
@router.post("/findings/guidance", response_model=Guidance, response_model_exclude_none=True)
def findings_guidance(req: GuidanceRequest) -> dict[str, object]:
    """Real (CC-4): deterministic guidance from the knowledge graph in legal/kg/v1/."""
    from backend.app.kg.guidance import build_guidance
    from backend.app.kg.load import get_graph
    from backend.app.v2 import case_search

    finding = req.finding.model_dump()
    out = build_guidance(get_graph(), finding, signed=req.signed, state=req.state,
                         claim_value_inr=req.claim_value_inr)
    ids = case_search.related_case_ids(finding)  # CC-5: same search as /cases/search, verified only
    if ids is not None:
        out["related_case_ids"] = ids
    return out


@router.post("/cases/search", response_model=CaseSearchResponse, response_model_exclude_none=True)
def cases_search(req: CaseSearchRequest) -> dict[str, object]:
    """Real (CC-5): hybrid BM25 + dense search over data/cases; verified cases only; never padded."""
    from backend.app.v2 import case_search

    f = req.filters
    return case_search.search(req.finding.model_dump() if req.finding else None, req.query, top_k=req.top_k,
                              forum_type=f.forum_type if f else None, year_from=f.year_from if f else None)


@router.get("/cases/{case_id}", response_model=CaseDetail, response_model_exclude_none=True,
            responses={404: {"description": "Unknown case_id"}})
def case_detail(case_id: str):  # noqa: ANN201
    """Real (CC-5): verified cases only (unverified ones are 404 unless the local dev flag is on)."""
    from backend.app.v2 import case_search

    d = case_search.detail(case_id)
    if d is None:
        return JSONResponse(status_code=404, content={"detail": "Unknown case_id"})
    return d


# --------------------------------------------------------------------------- chat (CC-6)
@router.post("/chat", response_model=ChatResponse, response_model_exclude_none=True)
def chat(req: ChatRequest, request: Request):  # noqa: ANN201
    """Grounded answer from the document, the KG and verified cases. Uses only the provider the user
    selected (llm_mode); without one, retrieval_only. Nothing is logged except counts and timings."""
    if _rate_limited(request):
        return JSONResponse(status_code=429, content=_RATE_MSG)
    from backend.app.v2 import chat as chat_mod

    return chat_mod.answer(req.model_dump())


@router.post("/chat/stream")
def chat_stream(req: ChatRequest, request: Request):  # noqa: ANN201
    """Server-Sent Events: `token` events carry only text that already passed the citation check, then one
    `final` (ChatResponse JSON), or `error`."""
    if _rate_limited(request):
        return JSONResponse(status_code=429, content=_RATE_MSG)
    from backend.app.v2 import chat as chat_mod

    return StreamingResponse(chat_mod.stream(req.model_dump()), media_type="text/event-stream",
                             headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})


@router.post("/draft", response_model=DraftResponse, response_model_exclude_none=True)
def draft(req: DraftRequest) -> dict[str, object]:
    """Real for grievance_officer_complaint, legal_notice and consumer_complaint (CC-7). The other two
    types are sample-only stubs (`stub: true`; "stub" in /config draft_type_status).
    Personal fields are never logged."""
    from backend.app.kg.load import get_graph
    from backend.app.v2.drafter import build_draft

    return build_draft(get_graph(), req.model_dump())


DOCX_MEDIA = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@router.post("/draft/docx", responses={
    200: {"content": {DOCX_MEDIA: {}}}, 422: {"description": "Details missing"},
    501: {"description": "python-docx is not installed on the server"}})
def draft_docx(req: DraftRequest):  # noqa: ANN201
    """Proposed (CC-7): the same draft as /draft, as a Word file."""
    from fastapi.responses import Response

    from backend.app.kg.load import get_graph
    from backend.app.v2.drafter import build_draft, to_docx

    out = build_draft(get_graph(), req.model_dump())
    if out.get("missing_fields") and not out.get("sections"):
        return JSONResponse(status_code=422, content={
            "message": "Some required details are missing.", "missing_fields": out["missing_fields"]})
    try:
        data = to_docx(out)
    except ImportError:
        msg = "Word export is not available: python-docx is not installed on the server."
        return JSONResponse(status_code=501, content={"message": msg})
    return Response(content=data, media_type=DOCX_MEDIA,
                    headers={"Content-Disposition": f'attachment; filename="{req.draft_type}.docx"'})
