# ruff: noqa: E501
"""Extract the specified dark patterns from the CCPA Guidelines text -> legal/kg/v1/dark_patterns.yaml (CC-3c).

The number of patterns is counted from the text (Annexure 1 clauses "(n)" that open with a quoted name and
"means"/"mean"/"refers to"); nothing is assumed. Names, definitions and illustrations are copied from
`legal/sources/text/ccpa_dark_patterns_guidelines_2023/text.txt`. Only layout is changed: line breaks become
single spaces and the Gazette page headers/footers (page numbers, "THE GAZETTE OF INDIA : EXTRAORDINARY",
"[PART III-SEC.4]" and the Hindi running header) that fall in the middle of a clause are removed.
`provenance.quote` is an exact substring of the raw text.txt (line breaks included).

RELATED_TO edges to our clause types are PROPOSALS (status: proposal) and only where the official
definition or illustration plainly overlaps; a human confirms them.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
TEXT = ROOT / "legal" / "sources" / "text" / "ccpa_dark_patterns_guidelines_2023" / "text.txt"
INDEX = ROOT / "legal" / "sources" / "INDEX.csv"
OUT = ROOT / "legal" / "kg" / "v1" / "dark_patterns.yaml"
SOURCE_FILE = "ccpa_dark_patterns_guidelines_2023.pdf"

OPENER = re.compile(r"\n[ \t]*\((\d{1,2})\)\s*\n\s*[“\"]\s*([^”\"]+?)\s*[”\"]\s+(means|mean|refers to)\b")
PAGE_NOISE = [
    re.compile(r"^\s*\[भाग III.*$", re.M), re.compile(r"^\s*भारत का रािपत्र.*$", re.M),
    re.compile(r"^\s*\d{1,2}\s*$", re.M), re.compile(r"^\s*THE GAZETTE OF INDIA : EXTRAORDINARY\s*$", re.M),
    re.compile(r"^\s*\[PART III.SEC\.4\]\s*$", re.M),
]

# Proposed links (dark pattern id -> clause type id, rationale quoting the official definition/illustration)
PROPOSED_LINKS = [
    ("subscription_trap", "auto_renewal_trap",
     "The definition covers hard or hidden cancellation of a paid subscription and forcing auto-debit authorisation for a free subscription."),
    ("saas_billing", "auto_renewal_trap",
     "The illustrations include free trials converted to paid without notice and auto-renewing subscriptions without telling users."),
    ("basket_sneaking", "auto_renewal_trap",
     "Only where the item added is a subscription: illustration (b) is a subscription automatically added at checkout."),
    ("confirm_shaming", "auto_renewal_trap",
     "Only where the nudge is about continuing a subscription: the definition names 'continuing a subscription of a service'."),
]


def snake(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def clean(s: str) -> str:
    for rx in PAGE_NOISE:
        s = rx.sub("", s)
    return re.sub(r"\s+", " ", s).strip()


def source_row() -> dict[str, str]:
    with INDEX.open(encoding="utf-8", newline="") as fh:
        return next(r for r in csv.DictReader(fh) if r["file"] == SOURCE_FILE)


def parse(text: str) -> list[dict[str, object]]:
    start = text.index("ANNEXURE 1")
    annex = text[start:]
    end = annex.find("Uploaded by Dte.")
    annex = annex[: end if end != -1 else len(annex)]
    marks = list(OPENER.finditer(annex))
    nums = [int(m.group(1)) for m in marks]
    if nums != list(range(1, len(nums) + 1)):
        raise SystemExit(f"annexure clauses not consecutive: {nums}")
    src = source_row()
    out = []
    for i, m in enumerate(marks):
        block_end = marks[i + 1].start() if i + 1 < len(marks) else len(annex)
        block = annex[m.start(): block_end]
        body_start = block.index(m.group(2)) - 1  # include the opening quote
        body = block[body_start:]
        defn_raw, _, ill_raw = body.partition("Illustrations:")
        illustrations = []
        if ill_raw.strip():
            parts = re.split(r"(?m)^\s*\(([a-z])\)\s*", ill_raw)
            # parts = [pre, 'a', text, 'b', text, ...]
            illustrations = [clean(f"({parts[k]}) {parts[k + 1]}") for k in range(1, len(parts) - 1, 2)]
        quote_start = text.index(body[:60]) if body[:60] in text else None
        raw_quote = None
        if quote_start is not None:
            raw_quote = text[quote_start: quote_start + 150]
            raw_quote = raw_quote[: raw_quote.rfind(" ")]
        out.append({
            "type": "DarkPattern", "id": snake(m.group(2)), "name": m.group(2),
            "annexure_ref": f"Annexure 1, clause ({m.group(1)})",
            "definition": clean(defn_raw), "illustrations": illustrations,
            "provenance": {
                "source_url": src["source_url"], "retrieved_on": src["retrieved_on"], "sha256": src["sha256"],
                "quote": raw_quote, "verified": "pending", "verified_by": "PENDING", "verified_on": None,
                "notes": "Text extracted from the Gazette PDF; the Gazette page headers inside clauses were removed. "
                         "Check against the original before marking checked_by_team."},
        })
    return out


def main() -> None:
    text = TEXT.read_text(encoding="utf-8")
    nodes = parse(text)
    edges = [{"from": a, "rel": "RELATED_TO", "to": b, "status": "proposal", "rationale": why}
             for a, b, why in PROPOSED_LINKS]
    if OUT.exists():  # keep review decisions made with apply_kg_review (same quote / same link)
        old = yaml.safe_load(OUT.read_text(encoding="utf-8")) or {}
        old_nodes = {n["id"]: n for n in old.get("nodes", [])}
        for n in nodes:
            o = old_nodes.get(n["id"])
            if o and o["provenance"].get("quote") == n["provenance"]["quote"]:
                for k in ("verified", "verified_by", "verified_on", "rejected", "review_note"):
                    if k in o["provenance"]:
                        n["provenance"][k] = o["provenance"][k]
        old_edges = {(e["from"], e["to"]): e for e in old.get("edges", [])}
        for e in edges:
            o = old_edges.get((e["from"], e["to"]))
            if o:
                e["status"], e["rationale"] = o.get("status", e["status"]), o.get("rationale", e["rationale"])
    doc = {"kg_version": "1.0.0", "nodes": nodes, "edges": edges}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    header = ("# Specified dark patterns, CCPA Guidelines for Prevention and Regulation of Dark Patterns, 2023, Annexure 1.\n"
              f"# Generated by scripts/v2/build_dark_patterns.py from the collected text: {len(nodes)} patterns found.\n"
              "# RELATED_TO edges are proposals for a human to confirm.\n")
    OUT.write_text(header + yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=100), encoding="utf-8")
    print(f"{len(nodes)} dark patterns -> {OUT.relative_to(ROOT)}: " + ", ".join(n["id"] for n in nodes))  # type: ignore[misc]


if __name__ == "__main__":
    main()
