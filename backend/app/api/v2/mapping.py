"""Clause-type catalogue and the mapping from the v1 analysis output to the v2 `Report`.

Clause-type ids follow docs/v2/DESIGN.md section 1a. The detectors are the 4 model labels and the
12 rules in `backend/app/lexguard.py`.

Severity cut-offs (finding weight, 0-100 scale used by the score):
    weight >= 20  -> "high"
    10 <= weight < 20 -> "medium"
    weight < 10   -> "low"   (includes model findings reduced to 4 by the safeguard check)

Band comes from the existing score levels: score < 25 -> looks_okay, < 55 -> read_carefully,
otherwise think_twice (see `lexguard.score`).
"""

from __future__ import annotations

import hashlib
import re
import secrets

from backend.app import legal

DISCLAIMER = (
    "Informational only, not legal advice. "
    "Consult a qualified lawyer or consumer helpline for your situation."
)

# (id, name, description). Detector ids in lexguard.py map to these ids via DETECTOR_TO_CLAUSE_TYPE.
CLAUSE_TYPES: list[tuple[str, str, str]] = [
    ("auto_renewal_trap", "Subscription renews and charges you automatically",
     "You are charged again automatically, and stopping it may be harder than signing up was."),
    ("price_increase_on_renewal", "Price can go up on renewal",
     "When the plan renews you may be charged a new, higher price instead of what you agreed to today."),
    ("data_selling", "Your data may be shared or sold",
     "Your personal information may be passed to other companies, for example for advertising."),
    ("forced_arbitration", "Disputes may be forced into private arbitration",
     "You may be pushed into a private dispute process instead of a consumer court."),
    ("one_sided_arbitrator", "The other side picks the judge",
     "Disputes go to an arbitrator chosen by the company, not by both sides."),
    ("class_action_waiver", "You can't join group complaints",
     "You give up the right to join other users in a group (class) case against the company."),
    ("unilateral_change", "They can change the rules",
     "The company can change these terms whenever it wants, and you may be bound by the new version."),
    ("account_termination", "They can close your account",
     "Your account or access can be suspended or closed at the company's discretion."),
    ("no_refunds", "Payments are final",
     "Money you pay may not be refunded, and access or purchases can be taken away without compensation."),
    ("virtual_currency_forfeiture", "Virtual money is not refundable",
     "Money spent on in-app coins, credits or virtual items is usually not refundable."),
    ("content_licence_grab", "They get rights over your content",
     "Things you upload or create can be used by the company, often for free and permanently."),
    ("liability_limitation", "Their responsibility is limited",
     "If something goes wrong, the company limits how much it is responsible for."),
    ("agree_by_use", "Using it means you agreed",
     "Simply using the service counts as accepting everything in the document."),
    ("penalty_fee", "Penalties or extra charges",
     "There are fees or penalties you may have to pay, for example for late payment or leaving early."),
    ("hidden_non_refundable_deposit", "Deposit can be kept",
     "Money paid upfront may be kept, in part or in full, regardless of actual loss."),
    ("other_concern", "Other point worth checking",
     "A point raised by the language model whose quote was verified in the document."),
]

# Detector id used in lexguard.py (model label or rule key) -> clause type id
DETECTOR_TO_CLAUSE_TYPE: dict[str, str] = {
    "auto_renewal_trap": "auto_renewal_trap",
    "autodebit_no_reminder": "auto_renewal_trap",
    "data_selling": "data_selling",
    "forced_arbitration": "forced_arbitration",
    "hidden_non_refundable_deposit": "hidden_non_refundable_deposit",
    "unilateral_change": "unilateral_change",
    "account_termination": "account_termination",
    "virtual_currency": "virtual_currency_forfeiture",
    "content_license": "content_licence_grab",
    "liability_limit": "liability_limitation",
    "agree_by_using": "agree_by_use",
    "class_waiver": "class_action_waiver",
    "deposit_forfeit": "hidden_non_refundable_deposit",
    "one_sided_arbitrator": "one_sided_arbitrator",
    "price_increase": "price_increase_on_renewal",
    "no_refunds": "no_refunds",
    "penalty_fee": "penalty_fee",
    "llm": "other_concern",
}

BAND = {"proceed": "looks_okay", "caution": "read_carefully", "stop": "think_twice"}


def clause_type_catalogue() -> list[dict[str, object]]:
    out: list[dict[str, object]] = []
    for cid, name, desc in CLAUSE_TYPES:
        item: dict[str, object] = {"id": cid, "name": name, "description": desc}
        ids = legal.LABEL_TO_IDS.get(cid)
        if ids:
            item["statute_ids"] = list(ids)
        out.append(item)
    return out


def severity(weight: float) -> str:
    if weight >= 20:
        return "high"
    if weight >= 10:
        return "medium"
    return "low"


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def clause_ids(clauses: list[str]) -> list[str]:
    return [f"c{i + 1:03d}" for i in range(len(clauses))]


def locate_clause(quote: str, clauses: list[str]) -> int:
    """Index of the clause holding `quote` (exact, then contained, then 0)."""
    q = _norm(quote)
    normed = [_norm(c) for c in clauses]
    for i, c in enumerate(normed):
        if c == q:
            return i
    for i, c in enumerate(normed):
        if q and (q in c or c in q):
            return i
    return 0


def finding_id(clause_type: str, clause_id: str) -> str:
    return "f_" + hashlib.sha1(f"{clause_type}|{clause_id}".encode()).hexdigest()[:10]  # noqa: S324


def new_report_id() -> str:
    return "r_" + secrets.token_hex(8)


def map_finding(f: dict[str, object], clauses: list[str], ids: list[str]) -> dict[str, object]:
    detector = str(f["id"])
    ctype = DETECTOR_TO_CLAUSE_TYPE.get(detector, "other_concern")
    idx = locate_clause(str(f["quote"]), clauses)
    cid = ids[idx]
    weight = float(f["weight"])  # type: ignore[arg-type]
    raw_source = str(f["source"])
    source = "model" if raw_source == "model" else "rule" if raw_source == "rule" else "llm_verified"
    out: dict[str, object] = {
        "finding_id": finding_id(ctype, cid),
        "clause_type": ctype,
        "title": str(f["title"]),
        "severity": severity(weight),
        "weight": weight,
        "clause_id": cid,
        "quote": str(f["quote"]),
        "why": str(f.get("plain", "")),
        "source": source,
    }
    if source == "model":
        out["confidence"] = float(f.get("probability", 0.0))  # type: ignore[arg-type]
        out["reasons"] = [
            {"feature": str(t["token"]), "contribution": float(t["weight"])}
            for t in f.get("shap_tokens", [])  # type: ignore[union-attr]
        ]
        out["statute_ids"] = [str(x["id"]) for x in f.get("laws", [])]  # type: ignore[union-attr]
    elif source == "rule":
        out["reasons"] = [{"feature": f"rule:{detector}", "contribution": weight}]
    if f.get("mitigated"):
        out["mitigated"] = True
    return out
