"""Statute registry and label -> statute grounding for the demo.

Every entry needs a human check against its official source before it is relied on:
verified_by stays "PENDING" until Rahul confirms it (Phase 3 sign-off).
"""

from __future__ import annotations

import re

STATUTES: dict[str, dict[str, str]] = {
    "RBI-EMANDATE-2026": {
        "title": "RBI Digital Payments – E-mandate Framework, 2026",
        "section": "Pre-transaction notification; registration and revocation",
        "summary": "Recurring debits need a registered e-mandate, an alert at least 24 hours before each "
        "debit with an option to opt out, and an easy way to withdraw the mandate.",
        "category": "auto_renewal_trap",
        "source_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13374",
        "verified_by": "PENDING",
    },
    "CCPA-DP-2023-SUB": {
        "title": "CCPA Guidelines for Prevention and Regulation of Dark Patterns, 2023",
        "section": "Annexure 1 – Subscription trap",
        "summary": "Making cancellation hard, hiding renewal terms or silently converting a free trial "
        "into a paid plan is listed as a prohibited dark pattern.",
        "category": "auto_renewal_trap",
        "source_url": "https://consumeraffairs.nic.in",
        "verified_by": "PENDING",
    },
    "DPDP-2023-SEC-6": {
        "title": "Digital Personal Data Protection Act, 2023",
        "section": "Section 6 – Consent",
        "summary": "Consent must be free, specific, informed, unconditional and unambiguous, limited to "
        "the data needed for the stated purpose.",
        "category": "data_selling",
        "source_url": "https://www.meity.gov.in",
        "verified_by": "PENDING",
    },
    "ACA-1996-SEC-12-5": {
        "title": "Arbitration and Conciliation Act, 1996",
        "section": "Section 12(5) read with the Seventh Schedule",
        "summary": "A person with a listed relationship to a party cannot act as arbitrator, which "
        "undermines one-sided appointment of a sole arbitrator.",
        "category": "forced_arbitration",
        "source_url": "https://www.indiacode.nic.in",
        "verified_by": "PENDING",
    },
    "CPA-2019-FORUM": {
        "title": "Consumer Protection Act, 2019",
        "section": "Consumer Commissions (District, State, National)",
        "summary": "Consumers can file complaints before Consumer Commissions; clauses claiming to "
        "remove that access deserve scrutiny.",
        "category": "forced_arbitration",
        "source_url": "https://www.indiacode.nic.in",
        "verified_by": "PENDING",
    },
    "ICA-1872-SEC-74": {
        "title": "Indian Contract Act, 1872",
        "section": "Section 74 – Compensation for breach where penalty stipulated",
        "summary": "Recovery under a penalty or forfeiture clause is limited to reasonable "
        "compensation, not an automatic windfall.",
        "category": "hidden_non_refundable_deposit",
        "source_url": "https://www.indiacode.nic.in",
        "verified_by": "PENDING",
    },
    "TNRRRLT-2017": {
        "title": "Tamil Nadu Regulation of Rights and Responsibilities of Landlords and Tenants Act, 2017",
        "section": "Security deposit and Rent Authority / Rent Court provisions",
        "summary": "Regulates security deposits and routes tenancy disputes to the Rent Authority and "
        "Rent Court. Applies only to tenancies in Tamil Nadu.",
        "category": "hidden_non_refundable_deposit",
        "source_url": "https://www.indiacode.nic.in",
        "verified_by": "PENDING",
    },
}

LABEL_TO_IDS: dict[str, list[str]] = {
    "auto_renewal_trap": ["RBI-EMANDATE-2026", "CCPA-DP-2023-SUB"],
    "data_selling": ["DPDP-2023-SEC-6"],
    "forced_arbitration": ["ACA-1996-SEC-12-5", "CPA-2019-FORUM"],
    "hidden_non_refundable_deposit": ["ICA-1872-SEC-74", "TNRRRLT-2017"],
}

_TENANCY = re.compile(r"\b(landlord|tenant|lessee|lessor|licensor|licensee|lease|rent(al)?|premises|flat)\b", re.I)
_TAMIL_NADU = re.compile(r"\b(chennai|tamil\s*nadu|coimbatore|madurai|tiruchirappalli|trichy|salem)\b", re.I)


def ground(labels: list[str], clause: str) -> list[dict[str, str]]:
    """Return only statutes that match the clause's own labels (strict category scoping)."""
    out: list[dict[str, str]] = []
    for lbl in labels:
        for sid in LABEL_TO_IDS.get(lbl, []):
            if sid == "TNRRRLT-2017" and not (_TENANCY.search(clause) and _TAMIL_NADU.search(clause)):
                continue
            out.append({"id": sid, **STATUTES[sid]})
    return out
