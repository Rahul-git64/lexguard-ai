# ruff: noqa: E501
"""CC-11: the known miss - recurring charges with no reminder, or cancellation only offline."""

from __future__ import annotations

import pytest

from backend.app import lexguard

KEY = "autodebit_no_reminder"
CTX = "Your gym membership fee is debited every month through e-NACH. "


def hits(*clauses: str) -> list[dict]:
    return [f for f in lexguard.rule_findings(list(clauses)) if f["id"] == KEY]


@pytest.mark.parametrize("clause", [
    "No reminder will be sent before a debit and cancellation is possible only by visiting a branch.",
    "No reminder will be sent before a debit.",
    "We will not send you any reminder before your subscription renews.",
    "Your card is charged each month without any prior notice.",
    "The plan renews automatically and we debit your account without further intimation.",
    "No prior notice is given before any auto-debit from your account.",
    "Cancellation of your membership is accepted only by registered post.",
    "To cancel the subscription you may do so only by calling our office.",
    "You can cancel the autopay only in person at the home branch.",
])
def test_positive(clause: str) -> None:
    assert hits(CTX, clause), clause


@pytest.mark.parametrize("clause", [
    "You can cancel online anytime; we send a reminder 24 hours before each debit.",
    "You may cancel online or by visiting a branch.",
    "Cancel only through the app, or by phone or email.",
    "Cancellation is possible by visiting a branch, by post or in the app.",
    "We will send you a reminder before every payment.",
    "We may change these terms without notice.",
    "Your account may be closed without notice if you break the law.",
])
def test_safe_lookalikes(clause: str) -> None:
    assert not hits(CTX, clause), clause


def test_one_off_booking_is_not_a_recurring_charge() -> None:
    assert not hits("This hall booking can be cancelled only by visiting our office.")


def test_analyze_flags_the_known_miss_once_as_auto_renewal(client, check) -> None:
    text = ("Terms of Membership. The membership fee of Rs. 1,500 is collected every month through e-NACH. "
            "No reminder will be sent before a debit and cancellation is possible only by visiting a branch. "
            "Members must follow the gym rules at all times.")
    r = client.post("/api/v2/analyze", json={"text": text, "include_summary": False})
    check("/api/v2/analyze", "post", r)
    found = [f for f in r.json()["findings"] if f["clause_type"] == "auto_renewal_trap"]
    assert any("No reminder will be sent" in f["quote"] for f in found)
    quotes = [f["quote"] for f in found]
    assert len(quotes) == len(set(quotes))
