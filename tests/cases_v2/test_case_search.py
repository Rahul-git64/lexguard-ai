# ruff: noqa: E501
"""CC-5: case index chunking, verbatim passages, verified-only search, dev flag, never padded."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from backend.app.v2 import case_index as CI
from backend.app.v2 import case_search

ROOT = Path(__file__).resolve().parent.parent.parent
INDEX = ROOT / "artifacts" / "case_index"
needs_index = pytest.mark.skipif(not (INDEX / "MANIFEST.json").exists(),
                                 reason="run scripts/v2/build_case_index.py first")


# --------------------------------------------------------------------------- chunking (pure)
def _para(n: int, word: str = "word") -> str:
    return " ".join(f"{word}{i}" for i in range(n)) + "."


def test_chunks_are_exact_spans_with_bounds_and_overlap() -> None:
    text = "\n\n".join(_para(70, f"p{k}w") for k in range(10))
    chunks, _ = CI.chunk_text(text)
    assert len(chunks) > 2
    for c in chunks[:-1]:
        assert CI.MIN_WORDS <= c["n_words"] <= CI.MAX_WORDS
    for c in chunks:
        span = text[c["char_start"]: c["char_end"]]
        assert span.split() == c["text"].split()
    for a, b in zip(chunks, chunks[1:], strict=False):
        assert b["char_start"] < a["char_end"], "consecutive chunks overlap"
    assert chunks[-1]["char_end"] == len(text.rstrip())


def test_page_numbers_skipped_but_offsets_kept() -> None:
    text = "CONSUMER AUTHORITY\nThe order begins here.\n12\nIt continues after the page break.\n" \
           "CONSUMER AUTHORITY\nMore text.\nCONSUMER AUTHORITY\n- 3 -\nEnd."
    chunks, junk = CI.chunk_text(text)
    skipped = {line for _, _, line in junk}
    assert {"12", "- 3 -", "CONSUMER AUTHORITY"} <= skipped
    (c,) = chunks
    assert "12" not in c["text"].split() and "AUTHORITY" not in c["text"]
    assert text[c["char_start"]: c["char_end"]].startswith("The order begins")
    for s, e, line in junk:
        assert text[s:e].strip() == line


def test_list_markers_are_not_treated_as_headers() -> None:
    text = "i.\nFirst point.\ni.\nSecond point.\ni.\nThird point."
    _, junk = CI.chunk_text(text)
    assert not junk


def test_never_split_inside_a_quote() -> None:
    before = _para(150, "a")
    quote = "“" + " ".join(f"q{i}" for i in range(60)) + ". End of clause.”"
    text = before + " " + quote + " " + _para(150, "z")
    chunks, _ = CI.chunk_text(text)
    q0, q1 = text.index("“"), text.index("”") + 1
    for c in chunks:
        # a chunk boundary may not fall strictly inside the quotation
        assert not (q0 < c["char_end"] < q1), "chunk ends inside the quoted clause"


def test_terms_light_stemming() -> None:
    assert CI.terms("Renewals renewed renewing the subscriptions") == ["renewal", "renew", "renew", "subscription"]


# --------------------------------------------------------------------------- built index
@pytest.fixture(scope="module")
def ix() -> CI.CaseIndex:
    if not (INDEX / "MANIFEST.json").exists():
        pytest.skip("run scripts/v2/build_case_index.py first")
    return CI.CaseIndex()


@needs_index
def test_manifest_matches_case_texts() -> None:
    m = json.loads((INDEX / "MANIFEST.json").read_text(encoding="utf-8"))
    for cid, info in m["cases"].items():
        text = (ROOT / "data" / "cases" / cid / "text.txt").read_bytes()
        assert hashlib.sha256(text).hexdigest() == info["text_sha256"], f"{cid}: index is stale - rebuild"
    assert m["n_chunks"] == sum(c["chunks"] for c in m["cases"].values())
    assert m["dense"]["available"] is False or m["dense"]["licence"]
    assert m["tau_dense"] is not None, "tau not tuned: run scripts/v2/eval_case_retrieval.py --tune"


@needs_index
def test_every_chunk_passage_is_a_substring(ix) -> None:
    for i, c in enumerate(ix.chunks):
        text = ix.library[c["case_id"]]["text"]
        p = ix.passage(i)
        assert p and p in text and text[c["char_start"]: c["char_end"]] == p


def _review_state(ix, monkeypatch, verified: set[str] = frozenset(), draft: set[str] = frozenset()) -> None:
    """Pin every case's review status for one test, independent of the live review in data/cases (which is not
    touched): the listed ids are verified / draft, every other case is "collected" (unreviewed)."""
    lib = {cid: {**e, "status": "verified" if cid in verified else "draft" if cid in draft else "collected"}
           for cid, e in ix.library.items()}
    monkeypatch.setattr(ix, "library", lib)


@needs_index
def test_default_returns_only_verified(ix, monkeypatch) -> None:
    monkeypatch.delenv("LEXGUARD_INCLUDE_UNVERIFIED", raising=False)
    q = "automatic renewal of subscription and auto debit without consent"
    _review_state(ix, monkeypatch)
    assert ix.search(q, "auto_renewal_trap") == [], "nothing verified -> nothing returned"
    _review_state(ix, monkeypatch, verified={"ccpa-2025-axelia-pharmeasy"})
    res = ix.search(q, "auto_renewal_trap")
    assert [r["case_id"] for r in res] == ["ccpa-2025-axelia-pharmeasy"]
    r = res[0]
    text = ix.library[r["case_id"]]["text"]
    assert r["matched_passage"] in text
    assert not r["title"].startswith(CI.UNVERIFIED_PREFIX)
    assert 0 <= r["relevance"] <= 1


@needs_index
def test_dev_flag_includes_collected_with_prefix(ix, monkeypatch) -> None:
    _review_state(ix, monkeypatch)
    monkeypatch.setenv("LEXGUARD_INCLUDE_UNVERIFIED", "1")
    res = ix.search("hidden charges added at checkout drip pricing", None, top_k=10)
    assert res, "expected unverified matches under the dev flag"
    for r in res:
        assert r["title"].startswith(CI.UNVERIFIED_PREFIX)
        assert r["matched_passage"] in ix.library[r["case_id"]]["text"]
    monkeypatch.setenv("LEXGUARD_INCLUDE_UNVERIFIED", "0")
    assert ix.search("hidden charges added at checkout drip pricing", None) == []


@needs_index
def test_never_padded(ix, monkeypatch) -> None:
    monkeypatch.setenv("LEXGUARD_INCLUDE_UNVERIFIED", "1")
    assert ix.search("photosynthesis in chloroplasts of maize leaves", None) == []
    assert ix.search("recipe for paneer butter masala with cream", None) == []


@needs_index
def test_filters(ix, monkeypatch) -> None:
    monkeypatch.setenv("LEXGUARD_INCLUDE_UNVERIFIED", "1")
    q = "hidden charges added at checkout drip pricing"
    assert ix.search(q, None, forum_type="supreme_court") == []
    for r in ix.search(q, None, year_from=2026, top_k=10):
        assert r["date"] >= "2026"


@needs_index
def test_detail_verified_only(ix, monkeypatch) -> None:
    monkeypatch.delenv("LEXGUARD_INCLUDE_UNVERIFIED", raising=False)
    _review_state(ix, monkeypatch, draft={"ccpa-2024-zomato"})
    assert ix.detail("ccpa-2025-axelia-pharmeasy") is None
    _review_state(ix, monkeypatch, verified={"ccpa-2025-axelia-pharmeasy"}, draft={"ccpa-2024-zomato"})
    d = ix.detail("ccpa-2025-axelia-pharmeasy")
    text = ix.library["ccpa-2025-axelia-pharmeasy"]["text"]
    assert d is not None and d["clause_types"] == ["auto_renewal_trap"]
    assert d["matched_passage"] in text and all(p in text for p in d["key_passages"])
    monkeypatch.setenv("LEXGUARD_INCLUDE_UNVERIFIED", "1")
    draft = ix.detail("ccpa-2024-zomato")
    assert draft["title"].startswith(CI.UNVERIFIED_PREFIX)
    assert "outcome" not in draft and draft["clause_types"] == []  # unreviewed draft meta is not trusted


@needs_index
def test_finding_query_uses_kg(ix) -> None:
    from backend.app.kg.load import get_graph

    q, ct, dps = CI.finding_query(get_graph(), {"clause_type": "auto_renewal_trap", "quote": "renews every month"})
    assert ct == "auto_renewal_trap" and "auto renewal" in q and "renews every month" in q
    assert "subscription_trap" in dps
    q2, ct2, _ = CI.finding_query(get_graph(), {"clause_type": "not_a_type", "quote": "x"})
    assert ct2 is None and q2 == "x"


# --------------------------------------------------------------------------- API
@needs_index
def test_api_search_and_guidance_verified_only(client, check, monkeypatch) -> None:
    monkeypatch.delenv("LEXGUARD_INCLUDE_UNVERIFIED", raising=False)
    f = {"finding_id": "f1", "clause_type": "auto_renewal_trap", "title": "t", "severity": "high", "weight": 25,
         "clause_id": "c1", "quote": "Your subscription renews automatically and we debit your card.", "why": "w",
         "source": "rule"}
    r = client.post("/api/v2/cases/search", json={"finding": f})
    check("/api/v2/cases/search", "post", r)
    ix = case_search.get_index()
    assert all(ix.library[x["case_id"]]["status"] == "verified" for x in r.json()["results"])
    _review_state(ix, monkeypatch, verified={"ccpa-2025-axelia-pharmeasy"})
    r = client.post("/api/v2/cases/search", json={"finding": f})
    assert [x["case_id"] for x in r.json()["results"]] == ["ccpa-2025-axelia-pharmeasy"]
    g = client.post("/api/v2/findings/guidance", json={"finding": f}).json()
    assert all(ix.library[c]["status"] == "verified" for c in g["related_case_ids"])

    monkeypatch.setenv("LEXGUARD_INCLUDE_UNVERIFIED", "1")
    r = client.post("/api/v2/cases/search", json={"finding": f, "top_k": 5})
    check("/api/v2/cases/search", "post", r)
    assert any(x["title"].startswith("[UNVERIFIED] ") for x in r.json()["results"])
    for x in r.json()["results"]:
        assert x["title"].startswith("[UNVERIFIED] ") == (ix.library[x["case_id"]]["status"] != "verified")
        assert x["matched_passage"] in ix.library[x["case_id"]]["text"]
    g = client.post("/api/v2/findings/guidance", json={"finding": f}).json()
    assert all(ix.library[c]["status"] == "verified" for c in g["related_case_ids"]), "guidance ignores the dev flag"
    if r.json()["results"]:
        cid = r.json()["results"][0]["case_id"]
        d = client.get(f"/api/v2/cases/{cid}")
        check("/api/v2/cases/{case_id}", "get", d)


@needs_index
def test_api_free_text_and_empty(client, check, monkeypatch) -> None:
    monkeypatch.delenv("LEXGUARD_INCLUDE_UNVERIFIED", raising=False)
    r = client.post("/api/v2/cases/search", json={"query": "refund not given"})
    check("/api/v2/cases/search", "post", r)
    r = client.post("/api/v2/cases/search", json={})
    check("/api/v2/cases/search", "post", r)
    assert r.json()["results"] == [] and r.json()["note"]


def test_health_reports_case_components(client) -> None:
    comps = client.get("/api/v2/health").json()["components"]
    assert comps["case_library"] in ("ok", "unavailable") and comps["case_dense"] in ("ok", "unavailable")
