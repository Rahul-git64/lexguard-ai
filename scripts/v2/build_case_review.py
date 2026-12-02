# ruff: noqa: E501
"""Build docs/v2/CASE_REVIEW.csv: one triage row per CCPA order in data/cases/ (CC-3b).

The judgments below (in_scope, proposed_clause_types, notes) were written by reading each order's
allegations and operative part. They are proposals for the human reviewer, not facts.

Every quote is located in the RAW text.txt (original line breaks kept) and must be an exact substring.
A quote is given as (start phrase, end phrase); both are matched with flexible whitespace and the
raw span from the start of the first to the end of the second is copied verbatim, OCR errors included.
If a quote cannot be found the script stops and names the case.

Columns: case_id, title, date, in_scope, proposed_clause_types, operative_quote, penalty_quote,
penalty_corrected (human), approve (human), notes, reviewer_note (human).
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
CASES = ROOT / "data" / "cases"
OUT = ROOT / "docs" / "v2" / "CASE_REVIEW.csv"
COLUMNS = ["case_id", "title", "date", "in_scope", "proposed_clause_types", "proposed_dark_patterns",
           "operative_quote", "penalty_quote", "penalty_corrected", "approve", "notes", "reviewer_note"]

NO_PEN = ""  # no penalty in this order

# case_id -> (in_scope, proposed clause types, (op_start, op_end), penalty phrase or "", notes)
REVIEW: dict[str, tuple[str, str, tuple[str, str], str, str]] = {
    "ccpa-2023-google-gpay": ("partial", "", (
        "The Company is directed to pro-actively approach the remaining 47 consumers",
        "will be refunded by the Company."), NO_PEN,
        "Suo-motu order about G-Pay refunds of amounts deducted unnecessarily. A refund-handling matter, not a contract clause, so no clause type fits. No penalty."),
    "ccpa-2023-makemytrip": ("partial", "", (
        "Therefore the issue stands resolved", "the matter stands closed."), NO_PEN,
        "Refund grievances for flights cancelled in COVID lockdown; matter closed after refunds. Not a contract clause; no clause type. No penalty."),
    "ccpa-2023-unacademy": ("no", "", (
        "The opposite party shall pay a penalty of Rs.1,00,000/-", "affected the consumers as a class."),
        "penalty of Rs.1,00,000/-",
        "Misleading advertisement about UPSC rankers (marketing claims). Advertisement-only order, so out of scope."),
    "ccpa-2024-indigo-interglobe": ("yes", "", (
        "In view of the above, the Central Authority issues the following directions: a. The Airline is hereby directed",
        "the same will be auto assigned."), NO_PEN,
        "Dark patterns at booking: paid-seat prompts and 'confirm shaming' in the app. No existing clause type matches (consent / interface design). No penalty."),
    "ccpa-2024-swiggy": ("partial", "", (
        "The Company is directed to submit a tabular sheet detailing",
        "including the specific number of refunds issued to consumers."), NO_PEN,
        "Non-refund of amounts and deficiency in service (stale food refunds); directions to report and fix grievance process; referred to DG (Investigation). Refund handling, not a clause. No penalty."),
    "ccpa-2024-zomato": ("partial", "", (
        "The Company is directed to submit the updated status of 7938 grievances", "in a tabular sheet."), NO_PEN,
        "Non-refund grievances on NCH and missing grievance-officer details (E-Commerce Rules 4(2)(d)); directions to report. Not a clause. No penalty."),
    "ccpa-2025-axelia-pharmeasy": ("yes", "auto_renewal_trap", (
        "b) That the opposite party shall discontinue", "Dark Patterns, 2023."), "penalty of = 2, 00,000",
        "PharmEasy PLUS membership (299 for 3 months) was auto-added to the cart at checkout. The order calls it 'Basket Sneaking' and directs ending the 'auto subscription' feature and obtaining explicit consent. Mapped to auto_renewal_trap because a paid subscription was activated without consent. The rupee sign is read as '=' by OCR."),
    "ccpa-2025-bookmyshow": ("yes", "", (
        "CCPA hereby issues the following directions to the Opposite Party: a. Furnish details",
        "total amount received through this initiative."), NO_PEN,
        "Rs. 1 per ticket added as a pre-ticked 'BookASmile' contribution, which the order treats as Basket Sneaking. A pre-ticked add-on is not a subscription, so no existing clause type matches. Directions ask for information only; no penalty in this order."),
    "ccpa-2025-enroots-horizon": ("no", "", (
        "the CCPA rules that opposite party shall pay a penalty of", "affected the consumers as a class."),
        "penalty of = 50,000/-",
        "Direct-selling company that did not publish required information (Direct Selling Rules 4 and 5). Out of scope."),
    "ccpa-2025-firstcry": ("partial", "", (
        "the Opposite party shall pay a penalty of", "affected the consumers as a class."),
        "penalty of = 2,00,000/-",
        "Price display: 'MRP inclusive of all taxes' while GST was levied again on the discounted price at checkout. A pricing practice, not a contract clause. Partly relevant as a checkout practice."),
    "ccpa-2025-jiomart": ("no", "", (
        "the opposite party is directed to Pay a penalty of 1,00,000", "misleading advertisement and unfair trade practice."),
        "penalty of 1,00,000",
        "Walkie-talkies sold without required disclosures (product-compliance listing). Out of scope."),
    "ccpa-2025-rapido": ("no", "", (
        "Therefore, CCPA is satisfied that opposite party has engaged in unfair trade practice, false or misleading advertisement",
        "in addition to the other consequences."), NO_PEN,
        "Misleading advertisement ('Guaranteed Auto', 'Auto in 5 min or get Rs 50'). Out of scope. The PDF text ends at paragraph 54 followed by annexures: there are no directions and no penalty amount in this file. Please check the PDF; the operative pages may be missing from the file on the portal."),
    "ccpa-2025-talk-pro": ("no", "", (
        "The opposite shall pay a penalty of", "misleading advertisement and unfair trade practice."),
        "penalty of % 1,00,000/-",
        "Walkie-talkies listed without disclosures. Out of scope. The rupee sign is read as '%'."),
    "ccpa-2025-zepto": ("yes", "auto_renewal_trap", (
        "That the opposite party shall pay the penalty of", "Dark Patterns, 2023."), "penalty of = 7,00,000",
        "Drip pricing and Basket Sneaking: a pre-ticked Zepto Pass membership fee was added at checkout without consent. WEAK MATCH: mapped to auto_renewal_trap because a paid membership was added without consent, but the order does not mention renewal. Reviewer decides; leave blank if you disagree."),
    "ccpa-2026-agoda": ("partial", "", (
        "(i) The Opposite Party shall continue to maintain a direct, prominent hyperlink",
        "dedicated nodal contact details."), NO_PEN,
        "Complaint about unreachable customer care, hotel and cancellation problems; the order is about a visible grievance-officer link and nodal team under the E-Commerce Rules. Not a clause. No penalty."),
    "ccpa-2026-amazon-inflated-price": ("partial", "", (
        "Consequently, on the basis of the material placed before it", "present matters is disposed of."), NO_PEN,
        "Alleged dark pattern of overcharging above MRP; the CCPA found the allegation NOT established (the compared MRPs were for different products) and disposed of the matter. Include only if you want negative examples. No penalty."),
    "ccpa-2026-dark-pattern-2026-07": ("yes", "", (
        "the opposite party is directed to pay a penalty of", "$1,00,000/-."), "penalty of $1,00,000/-",
        "SpiceJet (the title does not name it): pre-ticked checkbox enrolling the consumer in the SpiceClub loyalty programme, and newsletter consent set by default. Consent mechanics; no existing clause type matches. The rupee sign is read as '$'."),
    "ccpa-2026-flipkart-inflated-price": ("partial", "", (
        "Consequently, on the basis of the material placed before it", "present matters is disposed of."), NO_PEN,
        "Same matter as the Amazon order: allegation of overcharging above MRP NOT established; matter disposed of. Negative example only. No penalty."),
    "ccpa-2026-mcafee": ("yes", "auto_renewal_trap", (
        "that the opposite party is directed to pay a penalty of", "=1,00,000."), "penalty of =1,00,000",
        "Subscription renewal notification offered only 'Accept Risk' or 'Renew Now' with no neutral Cancel or Skip choice (dark pattern at renewal). Mapped to auto_renewal_trap. The case number printed as 'YY-2/4/2025-CCPA' is an OCR error; do not rely on it."),
    "ccpa-2026-meta-facebook-marketplace": ("no", "", (
        "directed to Pay a penalty of $10,00,000/-", "misleading advertisement and unfair trade practice."),
        "penalty of $10,00,000/-",
        "Walkie-talkies listed on Facebook Marketplace without required approval. Out of scope. The rupee sign is read as '$'."),
    "ccpa-2026-namma-yatri": ("yes", "", (
        "Accordingly, the CCPA hereby closes the matter", "under the Consumer Protection Act, 2019:"), NO_PEN,
        "Ride-hailing app prompts to pay an extra 'tip' before the ride (manipulative tipping / 'Extra Fare'). The matter was closed after the feature was disabled, with a direction to stay compliant. No existing clause type matches. No penalty."),
    "ccpa-2026-ola-ani-technologies": ("yes", "", (
        "the opposite party is directed to pay a penalty of", "within 15 days of receipt of this Order."),
        "penalty of 710,00,000/- (Rupees Ten Lakh only)",
        "Ola app nudges to add a tip or 'add-on' above the upfront fare to get a ride faster. No existing clause type matches. The figure reads '710,00,000' in OCR; the text beside it says 'Rupees Ten Lakh only', so it is 10,00,000 (please confirm on the PDF)."),
    "ccpa-2026-pavitra-rishta": ("partial", "", (
        "i. The Opposite Party shall prominently and clearly disclose, upfront on its website",
        "prior to their availing such services."), NO_PEN,
        "Matrimony bureau charging a percentage of marriage expenses; direction to disclose the full pricing upfront. Pricing disclosure for a service, not a contract clause. No penalty."),
    "ccpa-2026-physicswallah": ("yes", "", (
        "the opposite party is directed to pay a penalty of", "= 5,00,000."), "penalty of = 5,00,000",
        "Pre-selected 'Donate for PW Foundation' adding Rs 10 to the bill (Basket Sneaking) and forced-action patterns. No existing clause type matches. The rupee sign is read as '='."),
    "ccpa-2026-roppen-rapido": ("yes", "", (
        "directed to pay a penalty of Rs. 10,00,000/-", "unfair trade practice under Consumer Protection Act, 2019."),
        "penalty of Rs. 10,00,000/-",
        "Rapido app prompts ('Higher the price, higher the chance of getting a ride') nudging riders to pay above the upfront fare. No existing clause type matches. The quote includes a page number ('30') as printed in the OCR text."),
}

# Dark patterns (ids from legal/kg/v1/dark_patterns.yaml). Only patterns the ORDER ITSELF finds or names as
# its basis are proposed. Each has a verbatim evidence span (start, end) from the order; shown flattened in notes.
Q = "“"  # opening curly quote, as printed in the orders
DARK: dict[str, tuple[list[str], list[tuple[str, str]], str]] = {
    "ccpa-2025-axelia-pharmeasy": (["basket_sneaking"], [(
        "The automatic inclusion of this membership without any affirmative action", "fits the definition of Basket Sneaking")], ""),
    "ccpa-2025-bookmyshow": (["basket_sneaking"], [("This amounts to", "Dark Patterns, 2023.")], ""),
    "ccpa-2025-zepto": (["basket_sneaking", "drip_pricing"], [("Drip Pricing: Misleading consumers", "without consumer consent.")],
                        "Interface Interference is mentioned in the DG report but the penalty cites only clauses (2) and (8), so it is not tagged."),
    "ccpa-2025-firstcry": (["drip_pricing"], [(
        "such conduct falls within the category of", "disclosed only at a later stage in the transaction flow.")], ""),
    "ccpa-2026-mcafee": (["confirm_shaming", "interface_interference", "trick_question", "forced_action"], [(
        "constituted multiple dark patterns prohibited under the Guidelines for Prevention and Regulation of Dark Patterns, 2023, including",
        "and “Forced Action’,")], ""),
    "ccpa-2026-dark-pattern-2026-07": (["trick_question", "interface_interference", "forced_action"], [(
        "constituted multiple dark patterns prohibited under the Guidelines for Prevention and Regulation of Dark Patterns, 2023, including",
        "and “Forced Action’,")], ""),
    "ccpa-2026-physicswallah": (["basket_sneaking", "confirm_shaming", "forced_action"], [
        ("The CCPA also finds that the pre-selected donation checkbox amounts to", "“Basket Sneaking”."),
        ("and therefore falls within the prohibited category of", "“Confirm Shaming” under the Guidelines."),
        ("Such practice impaired consumer autonomy and falls within the prohibited category of", "“Forced Action” under the Guidelines.")],
        "Interface Interference appears only in the allegations, so it is not tagged."),
    "ccpa-2026-ola-ani-technologies": (["confirm_shaming"], [(
        "CCPA finds that the impugned interface constitutes a dark pattern", "specified in Clause 3 of Annexure 1 thereto")], ""),
    "ccpa-2026-roppen-rapido": (["confirm_shaming", "interface_interference"], [(
        "constitutes an additional and independent form of dark pattern, namely, Interface Interference,", "textual content of the prompts,")], ""),
}
NO_FINDING_NOTES = {
    "ccpa-2024-indigo-interglobe": "The notice raised 'Confirm Shaming'; the order states no finding on it, so no dark pattern is tagged.",
    "ccpa-2026-namma-yatri": "The order cites Confirm Shaming (clause 3) as the relevant definition but I found no sentence stating a finding, so none is tagged. Add it if you read it differently.",
    "ccpa-2026-amazon-inflated-price": "Drip pricing is quoted from the Guidelines only; the allegation was not established, so none is tagged.",
    "ccpa-2026-flipkart-inflated-price": "False Urgency and Drip pricing are quoted from the Guidelines only; the allegation was not established, so none is tagged.",
}
KNOWN_DARK = {n["id"] for n in yaml.safe_load((ROOT / "legal" / "kg" / "v1" / "dark_patterns.yaml").read_text(encoding="utf-8"))["nodes"]}


def _rx(phrase: str) -> str:
    return r"\s+".join(re.escape(tok) for tok in phrase.split())


def raw_span(text: str, start: str, end: str) -> str | None:
    m = re.search(_rx(start), text)
    if not m:
        return None
    e = re.search(_rx(end), text[m.start():])
    if not e:
        return None
    span = text[m.start(): m.start() + e.end()]
    return span if len(span) <= 900 else None


def build() -> list[dict[str, str]]:
    folders = sorted(p.name for p in CASES.iterdir() if p.is_dir())
    missing = set(folders) - set(REVIEW)
    extra = set(REVIEW) - set(folders)
    if missing or extra:
        raise SystemExit(f"REVIEW table out of sync. Missing: {sorted(missing)} Extra: {sorted(extra)}")
    rows = []
    for cid in folders:
        info_path = CASES / cid / ("meta.json" if (CASES / cid / "meta.json").exists() else "meta.draft.json")
        info = json.loads(info_path.read_text(encoding="utf-8"))
        text = (CASES / cid / "text.txt").read_text(encoding="utf-8")
        scope, types, (start, end), pen, notes = REVIEW[cid]
        quote = raw_span(text, start, end)
        if quote is None:
            raise SystemExit(f"{cid}: operative quote not found (or over 900 chars): {start!r} ... {end!r}")
        pen_quote = ""
        if pen:
            m = re.search(_rx(pen), text)
            if not m:
                raise SystemExit(f"{cid}: penalty quote not found: {pen!r}")
            pen_quote = text[m.start():m.end()]
        pats, spans, extra_note = DARK.get(cid, ([], [], ""))
        unknown = [x for x in pats if x not in KNOWN_DARK]
        if unknown:
            raise SystemExit(f"{cid}: unknown dark pattern id(s) {unknown}")
        evidence = []
        for a, b in spans:
            ev = raw_span(text, a, b)
            if ev is None:
                raise SystemExit(f"{cid}: dark-pattern evidence not found: {a!r} ... {b!r}")
            evidence.append(re.sub(r"\s+", " ", ev))
        if evidence:
            notes += " Dark-pattern evidence (verbatim from the order, line breaks shown as spaces): " + " | ".join(f"\"{e}\"" for e in evidence)
        for extra in (extra_note, NO_FINDING_NOTES.get(cid, "")):
            if extra:
                notes += " " + extra
        rows.append({"case_id": cid, "title": info["title"], "date": info["date"], "in_scope": scope,
                     "proposed_clause_types": types, "proposed_dark_patterns": ",".join(pats),
                     "operative_quote": quote, "penalty_quote": pen_quote,
                     "penalty_corrected": "", "approve": "", "notes": notes, "reviewer_note": ""})
    return rows


def main() -> None:
    if OUT.exists():
        # never overwrite the reviewer's work
        with OUT.open(encoding="utf-8-sig", newline="") as fh:
            if any(r.get("approve") or r.get("penalty_corrected") or r.get("reviewer_note") for r in csv.DictReader(fh)):
                raise SystemExit(f"{OUT.name} already has reviewer input; not overwriting.")
    rows = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8-sig", newline="") as fh:  # BOM so Excel reads UTF-8
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    counts = {k: sum(1 for r in rows if r["in_scope"] == k) for k in ("yes", "partial", "no")}
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} rows, in_scope {counts}")


if __name__ == "__main__":
    main()
