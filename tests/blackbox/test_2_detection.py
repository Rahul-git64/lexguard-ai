"""Unfair clauses get flagged, fair look-alikes do not, and quotes are verbatim."""

from __future__ import annotations

import pytest
from helpers import FAIR_DOC, PAIRS, UNFAIR_DOC, analyze, check, wrap

BANDS = {"looks_okay": 0, "read_carefully": 1, "think_twice": 2}


def _summary(report: dict) -> list[tuple]:
    return [
        (f["clause_type"], f["source"], f.get("mitigated", False), f["quote"][:60])
        for f in report["findings"]
    ]


def test_wrapper_alone_is_not_flagged() -> None:
    report = analyze(wrap("The Service lets you watch films and series on your own devices."))
    assert not report["findings"], _summary(report)


@pytest.mark.parametrize("topic", PAIRS)
def test_unfair_clause_is_flagged(topic: str) -> None:
    clause, accepted, _ = PAIRS[topic]
    report = analyze(wrap(clause))
    check("Report", report)
    got = {f["clause_type"] for f in report["findings"]}
    assert got & accepted, f"expected one of {accepted}, got {_summary(report)}"


@pytest.mark.parametrize("topic", PAIRS)
def test_fair_lookalike_is_not_flagged(topic: str) -> None:
    report = analyze(wrap(PAIRS[topic][2]))
    check("Report", report)
    flagged = [f for f in report["findings"] if not f.get("mitigated")]
    assert not flagged, _summary(report)


@pytest.mark.parametrize("doc", [UNFAIR_DOC, FAIR_DOC], ids=["unfair", "fair"])
def test_quotes_are_verbatim_and_point_at_their_clause(doc: str) -> None:
    report = analyze(doc)
    clauses = {c["clause_id"]: c["text"] for c in report["document"]["clauses"]}
    for f in report["findings"]:
        assert f["quote"] in doc, f"quote not verbatim: {f['quote']!r}"
        assert f["clause_id"] in clauses, f["clause_id"]
        assert f["quote"] in clauses[f["clause_id"]], (f["clause_id"], f["quote"])


def test_combined_unfair_document_flags_every_topic() -> None:
    report = analyze(UNFAIR_DOC)
    got = {f["clause_type"] for f in report["findings"]}
    missed = [t for t, (_, accepted, _f) in PAIRS.items() if not got & accepted]
    assert not missed, f"missed topics {missed}; got {sorted(got)}"


def test_fair_document_gets_a_better_band_than_unfair() -> None:
    fair, unfair = analyze(FAIR_DOC), analyze(UNFAIR_DOC)
    assert BANDS[fair["band"]] < BANDS[unfair["band"]], (
        fair["band"],
        fair["score"],
        unfair["band"],
        unfair["score"],
        _summary(fair),
    )


def test_statute_ids_and_clause_types_are_known() -> None:
    from helpers import get

    known = {c["id"] for c in get("/api/v2/knowledge/clause-types")}
    assert {f["clause_type"] for f in analyze(UNFAIR_DOC)["findings"]} <= known
