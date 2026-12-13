# ruff: noqa: E501
"""CC-6 drafter hook: rephrase_facts is off by default, rephrases only the facts, and keeps the user's words on
any doubt or failure. Fictional data only."""

from __future__ import annotations

from backend.app.kg.load import get_graph
from backend.app.v2.drafter import FACTS_KEPT, FACTS_NO_MODEL, build_draft, rewrite_facts
from tests.chat_v2.conftest import FakeProvider

FACTS = ("On 3 March 2026 I was charged Rs. 499 by Example Platform Pvt Ltd for order SAMPLE-ORDER-001 although "
         "I had cancelled the plan.")
GOOD = ("I had cancelled the plan, but on 3 March 2026 Example Platform Pvt Ltd still charged me Rs. 499 for order "
        "SAMPLE-ORDER-001.")


def _req(**extra: object) -> dict:
    return {"draft_type": "grievance_officer_complaint",
            "finding": {"finding_id": "f1", "clause_type": "auto_renewal_trap", "title": "t", "severity": "high",
                        "weight": 25, "clause_id": "C1", "quote": "Your plan renews automatically.", "why": "w",
                        "source": "rule"},
            "details": {"user_name": "SAMPLE USER", "user_email": "sample.user@example.org",
                        "other_party": "Example Platform Pvt Ltd", "order_or_account_id": "SAMPLE-ORDER-001",
                        "facts": FACTS},
            "remedy_wanted": ["refund"], **extra}


def _facts_section(d: dict) -> str:
    body = next(s["body"] for s in d["sections"] if FACTS[:20] in s["body"] or GOOD[:20] in s["body"])
    return body.split(". ", 1)[1] if body[0].isdigit() else body  # drop the paragraph number


def test_off_by_default_and_the_model_is_not_called(use_provider) -> None:
    fake = use_provider(FakeProvider(GOOD))
    assert rewrite_facts(FACTS) == (FACTS, None)
    d = build_draft(get_graph(), _req())
    assert _facts_section(d) == FACTS and not fake.calls


def test_faithful_rephrase_is_used(use_provider) -> None:
    fake = use_provider(FakeProvider(GOOD))
    d = build_draft(get_graph(), _req(rephrase_facts=True, llm_mode="local"))
    assert GOOD in d["body_markdown"] and FACTS not in d["body_markdown"]
    assert fake.calls and fake.calls[0][1] == [{"role": "user", "content": FACTS}], "only the facts are sent"
    assert d["metadata"]["sentences_dropped"] == 0


def test_changed_details_keep_the_users_words(use_provider) -> None:
    for bad in (GOOD.replace("499", "4,999"),                                   # changed amount
                GOOD + " This breaks Section 2(47) of the Consumer Protection Act, 2019.",  # added law
                GOOD.replace("Example Platform Pvt Ltd", "Example Platform Pvt Ltd and Acme Payments"),  # new name
                GOOD.replace(" for order SAMPLE-ORDER-001", "")):              # dropped id
        use_provider(FakeProvider(bad))
        text, warning = rewrite_facts(FACTS, "local", enabled=True)
        assert (text, warning) == (FACTS, FACTS_KEPT), bad


def test_failure_or_no_model_keeps_the_users_words(use_provider) -> None:
    assert rewrite_facts(FACTS, "local", enabled=True) == (FACTS, FACTS_NO_MODEL)
    use_provider(FakeProvider(error="timeout"))
    assert rewrite_facts(FACTS, "local", enabled=True) == (FACTS, FACTS_KEPT)


def test_warning_carries_no_personal_details(use_provider) -> None:
    use_provider(FakeProvider(GOOD.replace("499", "999")))
    d = build_draft(get_graph(), _req(rephrase_facts=True))
    assert FACTS_KEPT in d["warnings"]
    for w in d["warnings"]:
        assert "SAMPLE" not in w and "499" not in w and "example.org" not in w
