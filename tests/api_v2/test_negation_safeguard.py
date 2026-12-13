# ruff: noqa: E501
"""CC-12: a clause that itself says the opposite drops to low weight (black-box findings 1 and 2)."""

from __future__ import annotations

import pytest

from backend.app import lexguard as L


@pytest.mark.parametrize(("label", "clause"), [
    ("data_selling", "We never sell or rent your personal information. We share it only with the payment processor needed to complete your purchase."),
    ("data_selling", "We will not sell your data to anyone."),
    ("data_selling", "We share it for marketing only if you give separate consent, which you may withdraw at any time."),
    ("hidden_non_refundable_deposit", "The deposit is fully refundable and will be returned within 7 days, without any deduction."),
    ("hidden_non_refundable_deposit", "Your deposit will be refunded in full within 15 days."),
])
def test_plain_negation_is_recognised(label: str, clause: str) -> None:
    assert L.clause_negated(label, clause)


@pytest.mark.parametrize(("label", "clause"), [
    ("data_selling", "We do not sell your data, but we may share it with our marketing partners."),
    ("data_selling", "We never sell your name, however we may disclose your history to advertisers."),
    ("data_selling", "We will not sell your information except to data brokers."),
    ("data_selling", "We may sell your personal information to third parties."),
    ("data_selling", "We share data only with your explicit consent, which you hereby consent to by using the app."),
    ("data_selling", "We share your history with advertisers only with your prior consent, deemed given at sign-up."),
    ("data_selling", "You consent to us sharing your contacts with partners."),
    ("hidden_non_refundable_deposit", "The deposit is fully refundable, subject to deductions at our discretion."),
    ("hidden_non_refundable_deposit", "A full refund is not possible; the deposit is non-refundable."),
    ("hidden_non_refundable_deposit", "Rent is refunded in full but the deposit is forfeited."),
    ("hidden_non_refundable_deposit", "The deposit is refunded in full unless you leave early."),
    ("forced_arbitration", "We never sell your data."),
])
def test_wording_that_takes_it_back_stays_flagged(label: str, clause: str) -> None:
    assert not L.clause_negated(label, clause)


def test_only_model_findings_are_lowered_and_marked() -> None:
    clause = "We never sell or rent your personal information."
    f = [{"id": "data_selling", "source": "model", "quote": clause, "title": "t", "plain": "p", "weight": 26}]
    L.apply_safeguards(f, clause)
    assert f[0]["mitigated"] is True and f[0]["weight"] == 4
    g = [{"id": "data_selling", "source": "rule", "quote": clause, "title": "t", "plain": "p", "weight": 12}]
    L.apply_safeguards(g, clause)
    assert "mitigated" not in g[0]
