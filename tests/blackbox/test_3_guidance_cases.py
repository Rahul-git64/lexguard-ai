"""Guidance (law, source link, commission level) and the case library."""

from __future__ import annotations

import json
import re

import pytest
from helpers import PAIRS, check, finding_for, get, post, request

# DECISIONS #11: full guidance promised for these; others may use a general fallback until 14 Dec.
PRIORITY = {"auto_renewal", "data", "disputes", "changes", "class_action"}


def guidance(topic: str, **extra) -> dict:
    return post("/api/v2/findings/guidance", {"finding": finding_for(topic), **extra})


def commissions(data: dict) -> set[str]:
    out = set()
    for action in data["possible_actions"]:
        match = re.search(r"\b(District|State|National)\b.*Commission", action["forum_name"])
        if match:
            out.add(match.group(1))
    return out


@pytest.mark.parametrize("topic", PAIRS)
def test_guidance_shape_and_law_with_source_link(topic: str) -> None:
    data = guidance(topic, signed="unsure")
    check("Guidance", data)
    assert not data.get("stub")
    assert data["disclaimer"].strip()
    if topic in PRIORITY or data["laws"]:
        assert data["laws"], f"no law; note={data.get('note')!r}"
    else:
        assert data.get("note"), "no law and no honest gap note"
    for law in data["laws"]:
        assert law["source_url"].startswith("https://") or law["source_url"].startswith("http://")
        assert law["plain_english"].strip() and law["provision"].strip()
    assert data["possible_actions"], "nothing to file or do"


@pytest.mark.parametrize("topic", PAIRS)
def test_guidance_bracketed_ids_are_listed_in_references(topic: str) -> None:
    data = guidance(topic)
    text = json.dumps({k: v for k, v in data.items() if k != "references"})
    used = set(re.findall(r"\[((?:[A-Z][A-Z0-9]*)(?:-[A-Z0-9()]+)+)\]", text))
    listed = {r["id"] for r in data.get("references", [])}
    assert used <= listed, f"ids used but not in references: {used - listed}"


@pytest.mark.parametrize("topic", PAIRS)
def test_guidance_deadlines_name_their_provision(topic: str) -> None:
    for action in guidance(topic)["possible_actions"]:
        if action.get("deadline"):
            assert action.get("deadline_provision_id"), action


@pytest.mark.parametrize(
    ("value", "level"),
    [
        (10_000, "District"),
        (5_000_000, "District"),
        (5_000_001, "State"),
        (10_000_000, "State"),
        (20_000_000, "State"),
        (20_000_001, "National"),
        (50_000_000, "National"),
    ],
)
@pytest.mark.parametrize("topic", ["auto_renewal"])
def test_commission_level_follows_claim_value(topic: str, value: int, level: str) -> None:
    data = guidance(topic, claim_value_inr=value)
    names = [a["forum_name"] for a in data["possible_actions"]]
    assert commissions(data) == {level}, names


# Unfair-contract complaints start at the State Commission (CPA 2019 s.47(1)(a)(ii)); they move to
# the National Commission above Rs 10 crore (s.58(1)(a)(ii)).
@pytest.mark.parametrize(
    ("value", "level"),
    [(10_000, "State"), (100_000_000, "State"), (100_000_001, "National")],
)
@pytest.mark.parametrize("topic", ["deposit", "changes"])
def test_unfair_contract_commission_level(topic: str, value: int, level: str) -> None:
    data = guidance(topic, claim_value_inr=value)
    assert commissions(data) == {level}, [a["forum_name"] for a in data["possible_actions"]]


def test_already_signed_vs_not_yet() -> None:
    signed = guidance("auto_renewal", signed="already_signed")
    before = guidance("auto_renewal", signed="not_yet")
    assert before.get("before_signing"), "before_signing should be shown when not_yet"
    assert not signed.get("before_signing"), signed.get("before_signing")
    assert signed["if_signed"].get("immediate_steps")


# ------------------------------------------------------------------------------ cases


def search(**body) -> dict:
    data = post("/api/v2/cases/search", body)
    check("CaseSearchResponse", data)
    return data


@pytest.mark.parametrize("topic", PAIRS)
def test_case_search_results_resolve_to_real_cases(topic: str) -> None:
    data = search(finding=finding_for(topic))
    assert not data.get("stub")
    for case in data["results"]:
        assert case["source_url"].startswith("http")
        assert case["matched_passage"].strip()
        detail = get(f"/api/v2/cases/{case['case_id']}")
        check("CaseDetail", detail)
        assert (detail["title"], detail["source_url"]) == (case["title"], case["source_url"])
    if not data["results"]:
        assert data.get("note")


def test_guidance_related_cases_exist() -> None:
    for topic in PAIRS:
        for case_id in guidance(topic).get("related_case_ids", []):
            get(f"/api/v2/cases/{case_id}")


def test_unknown_case_is_404() -> None:
    status, _, _ = request("GET", "/api/v2/cases/no-such-case-blackbox")
    assert status == 404


@pytest.mark.parametrize(
    "query",
    ["zxqv blorf wuggle snorp", "how to grow tomatoes on a balcony in summer"],
    ids=["nonsense", "unrelated"],
)
def test_irrelevant_query_returns_no_cases_and_says_so(query: str) -> None:
    data = search(query=query)
    titles = [(c["title"], c["relevance"]) for c in data["results"]]
    assert not data["results"], titles
    assert data.get("note")


def test_top_k_and_filters_are_honoured() -> None:
    assert len(search(query="subscription refund", top_k=2)["results"]) <= 2
    data = search(
        query="unfair trade practice refund",
        filters={"forum_type": "consumer_commission", "year_from": 2020},
    )
    for case in data["results"]:
        assert case.get("forum_type") == "consumer_commission", case
        assert int(case["date"][:4]) >= 2020, case["date"]


def test_top_k_above_maximum_is_not_exceeded() -> None:
    status, _, payload = request("POST", "/api/v2/cases/search", {"query": "refund", "top_k": 500})
    assert status in (200, 422), status
    if status == 200:
        assert len(json.loads(payload)["results"]) <= 20
