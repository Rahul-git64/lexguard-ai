# ruff: noqa: E501
"""CC-12: error bodies never repeat what was sent (black-box finding 6). All markers are made up."""

from __future__ import annotations

import pytest

PII = "Zyxandra Quillfeather zyxandra.marker@example.test 9000012345 234567890123"
MARKERS = ["Zyxandra", "zyxandra.marker@example.test", "9000012345", "234567890123"]
MSG = [{"role": "user", "content": PII}]

CASES = [
    ("/api/v2/analyze", {"text": {"note": PII}}),
    ("/api/v2/analyze", {"text": "x", "doc_type": PII}),
    ("/api/v2/analyze", {"text": "x", PII: 1}),
    ("/api/v2/findings/guidance", {"state": PII}),
    ("/api/v2/cases/search", {"query": PII, "top_k": PII}),
    ("/api/v2/chat", {"messages": MSG}),
    ("/api/v2/chat", {"messages": [{"role": PII, "content": PII}], "document": {"clauses": []}}),
    ("/api/v2/chat/stream", {"messages": MSG}),
    ("/api/v2/draft", {"draft_type": "legal_notice", "details": {"user_name": PII}}),
    ("/api/v1/analyze", {"text": {"note": PII}}),
]


@pytest.mark.parametrize(("path", "body"), CASES)
def test_422_has_location_and_problem_only(client, path: str, body: dict) -> None:
    r = client.post(path, json=body)
    assert r.status_code == 422, r.text
    assert not [m for m in MARKERS if m in r.text], r.text
    for e in r.json().get("detail", []):
        assert set(e) == {"loc", "type", "msg"}


def test_malformed_json_is_not_echoed(client) -> None:
    r = client.post("/api/v2/chat", content=f'{{"text": "{PII}" '.encode(), headers={"Content-Type": "application/json"})
    assert r.status_code == 422 and not [m for m in MARKERS if m in r.text]


@pytest.mark.parametrize(("signed", "shown"), [("unsure", True), ("not_yet", True), ("already_signed", False)])
def test_before_signing_follows_the_contract(client, check, signed: str, shown: bool) -> None:
    finding = {"finding_id": "f1", "clause_type": "auto_renewal_trap", "title": "t", "severity": "high", "weight": 1,
               "clause_id": "c1", "quote": "It renews automatically.", "why": "w", "source": "rule"}
    r = client.post("/api/v2/findings/guidance", json={"finding": finding, "signed": signed})
    check("/api/v2/findings/guidance", "post", r)
    assert bool(r.json().get("before_signing")) is shown
