"""Service layer for /api/v2/cases/* and guidance related_case_ids (CC-5). See case_index.py."""

from __future__ import annotations

from backend.app.api.v2.mapping import DISCLAIMER
from backend.app.v2.case_index import NO_MATCH_NOTE, CaseIndex, finding_query, get_index

UNAVAILABLE_NOTE = "The case library is not available on this server right now."
EMPTY_QUERY_NOTE = "Give a finding or a search query."


def index_or_none() -> CaseIndex | None:
    try:
        return get_index()
    except Exception:  # noqa: BLE001
        return None


def status() -> tuple[str, str]:
    """(case_library, case_dense) component states for /health."""
    ix = index_or_none()
    if ix is None:
        return "unavailable", "unavailable"
    return "ok", "ok" if ix.dense_ok else "unavailable"


def _kg():  # noqa: ANN202
    from backend.app.kg.load import get_graph

    return get_graph()


def search(finding: dict | None, query: str | None, top_k: int = 5, forum_type: str | None = None,
           year_from: int | None = None, unverified_ok: bool | None = None) -> dict:
    base = {"disclaimer": DISCLAIMER, "stub": False}
    ix = index_or_none()
    if ix is None:
        return {"results": [], "note": UNAVAILABLE_NOTE, **base}
    if finding:
        q, ct, dps = finding_query(_kg(), finding)
    else:
        q, ct, dps = (query or "").strip(), None, set()
    if not q:
        return {"results": [], "note": EMPTY_QUERY_NOTE, **base}
    results = ix.search(q, ct, dps, top_k=top_k, forum_type=forum_type, year_from=year_from,
                        unverified_ok=unverified_ok)
    out: dict = {"results": results, **base}
    if not results:
        out["note"] = NO_MATCH_NOTE
    return out


def related_case_ids(finding: dict, top_k: int = 5) -> list[str] | None:
    """Verified cases only (the dev flag never applies here). None if the index is unavailable."""
    if index_or_none() is None:
        return None
    return [r["case_id"] for r in search(finding, None, top_k=top_k, unverified_ok=False)["results"]]


def detail(case_id: str) -> dict | None:
    ix = index_or_none()
    if ix is None:
        return None
    d = ix.detail(case_id)
    if d is not None:
        d["stub"] = False
    return d
