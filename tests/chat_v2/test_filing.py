# ruff: noqa: E501
"""CC-12: "where can I file / how long do I have" in sources-only mode names the forums and the two-year limit."""

from __future__ import annotations

import pytest

from tests.chat_v2.conftest import body


@pytest.mark.parametrize("question", [
    "Where can I file a complaint and how long do I have?",
    "Where do I complain about this?",
    "Which Commission should I approach?",
    "How long do I have to file a case?",
    "Is there a time limit?",
])
def test_forum_and_limitation_are_cited(client, question: str) -> None:
    res = client.post("/api/v2/chat", json=body(question)).json()
    assert res["metadata"]["mode"] == "retrieval_only"
    ids = {(c["kind"], c["ref_id"]) for c in res["citations"]}
    assert ("forum", "district-commission") in ids, res["answer"]
    assert ("statute", "CPA-2019-S69-1") in ids or ("provision", "CPA-2019-S69-1") in ids, ids
    assert "two years" in res["answer"] and "District Consumer Disputes Redressal Commission" in res["answer"]
    assert res["metadata"]["sentences_dropped"] == 0, res["answer"]


def test_other_questions_do_not_get_the_filing_block(client) -> None:
    res = client.post("/api/v2/chat", json=body("What does this clause mean for me?")).json()
    assert "Where you can file" not in res["answer"]
