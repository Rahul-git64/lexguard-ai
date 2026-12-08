# ruff: noqa: E501
"""Obviously fictional inputs for drafter tests (no real person or company)."""

from __future__ import annotations

FINDING = {
    "finding_id": "f_sample_1", "clause_type": "auto_renewal_trap", "title": "Subscription renews and charges you automatically",
    "severity": "high", "weight": 25, "clause_id": "c002",
    "quote": "Your plan renews automatically every month until you cancel.", "why": "w", "source": "model",
}
DATA_FINDING = {**FINDING, "finding_id": "f_sample_2", "clause_type": "data_selling", "title": "Your data may be shared or sold",
                "clause_id": "c005", "quote": "We may share your profile with our partners."}
UNFAIR_FINDING = {**FINDING, "finding_id": "f_sample_3", "clause_type": "unilateral_change", "title": "They can change the rules",
                  "clause_id": "c007", "quote": "We may change these terms at any time without notice."}

DETAILS = {
    "user_name": "SAMPLE USER", "user_address": "1 Sample Street, Sample City 000000", "user_email": "sample.user@example.org",
    "user_phone": "+91 00000 00000", "other_party": "Example Platform Pvt Ltd", "other_party_address": "2 Example Road, Example City 000000",
    "order_or_account_id": "SAMPLE-ORDER-001", "purchase_date": "1 March 2026",
    "facts": "I signed up for a free trial on 1 March 2026. On 1 April 2026 Rs. 999 was charged without any reminder.",
    "amount_inr": 999, "reply_within_days": 15, "problem_date": "1 April 2026", "place": "Sample District",
    "letter_date": "8 December 2026", "documents": ["Screenshot of the sign-up page", "Bank statement showing the charge"],
}
PERSONAL = ["SAMPLE USER", "1 Sample Street", "sample.user@example.org", "+91 00000 00000", "SAMPLE-ORDER-001"]
TYPES = ["grievance_officer_complaint", "legal_notice", "consumer_complaint"]


def request(draft_type: str, **extra) -> dict:
    body = {"draft_type": draft_type, "finding": dict(FINDING), "details": dict(DETAILS), "claim_value_inr": 999,
            "remedy_wanted": ["refund", "stop_practice"], "signed": False}
    body.update(extra)
    return body
