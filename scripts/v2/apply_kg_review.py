# ruff: noqa: E501
"""Apply the reviewer's decisions in docs/v2/KG_REVIEW.csv to legal/kg/v1/*.yaml (CC-4).

    python -m scripts.v2.apply_kg_review            # DRY RUN: validates and prints what would change
    python -m scripts.v2.apply_kg_review --apply    # writes the YAML files

approve = yes:
  node / legal edge -> provenance.verified "checked_by_team", verified_by = reviewer, verified_on = today
  RELATED_TO edge   -> status "confirmed"
  template          -> template_reviewed_by = reviewer
approve = no (your reviewer_note is stored):
  node / legal edge -> provenance.rejected true (the loader drops it, and edges touching a rejected node)
  RELATED_TO edge   -> status "rejected"
  template          -> fallback: true (general templates are used instead)
blank -> untouched. Any unknown value or unknown item blocks everything. Rebuilding the graph keeps these
decisions as long as the quote is unchanged. `checked_by_lawyer` is never set by this script.
"""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
CSV_PATH = ROOT / "docs" / "v2" / "KG_REVIEW.csv"
KG = ROOT / "legal" / "kg" / "v1"


def _header(text: str) -> str:
    lines = []
    for line in text.splitlines():
        if not line.startswith("#"):
            break
        lines.append(line)
    return "\n".join(lines) + ("\n" if lines else "")


def run(csv_path: Path, kg_dir: Path, reviewer: str, apply: bool) -> int:
    with csv_path.open(encoding="utf-8-sig", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if (r.get("approve") or "").strip()]
    docs = {p.name: (p, yaml.safe_load(p.read_text(encoding="utf-8")), _header(p.read_text(encoding="utf-8")))
            for p in sorted(kg_dir.glob("*.yaml"))}
    today = date.today().isoformat()
    errors, changes = 0, []
    for r in rows:
        decision = r["approve"].strip().lower()
        if decision not in ("yes", "no"):
            print(f"ERROR {r['item_id']}: approve must be yes, no or blank, got {decision!r}")
            errors += 1
            continue
        if r["kg_file"] not in docs:
            print(f"ERROR {r['item_id']}: unknown file {r['kg_file']}")
            errors += 1
            continue
        doc = docs[r["kg_file"]][1]
        if r["item_kind"] in ("node", "template"):
            item = next((n for n in doc.get("nodes", []) if n["id"] == r["item_id"]), None)
        else:
            item = next((e for e in doc.get("edges", []) if f"{e['from']}|{e['rel']}|{e['to']}" == r["item_id"]), None)
        if item is None:
            print(f"ERROR {r['item_id']}: not found in {r['kg_file']} (was the graph rebuilt? rebuild the sheet)")
            errors += 1
            continue
        if r["quote"] and (item.get("provenance") or {}).get("quote") != r["quote"].replace("\r\n", "\n"):
            print(f"ERROR {r['item_id']}: the quote in the sheet differs from the graph; rebuild the sheet")
            errors += 1
            continue
        note = (r.get("reviewer_note") or "").strip()
        if r["item_kind"] == "template":
            if decision == "yes":
                item["template_reviewed_by"] = reviewer
            else:
                item["fallback"] = True
                item["template_reviewed_by"] = f"REJECTED by {reviewer} {today}: {note or 'no note'}"
        elif r["type"] == "RELATED_TO":
            item["status"] = "confirmed" if decision == "yes" else "rejected"
            if note:
                item["rationale"] = f"{item.get('rationale', '')} Reviewer: {note}".strip()
        else:
            prov = item["provenance"]
            if decision == "yes":
                prov.update(verified="checked_by_team", verified_by=reviewer, verified_on=today)
                prov.pop("rejected", None)
            else:
                prov.update(rejected=True, verified="pending", verified_by=reviewer, verified_on=today)
            if note:
                prov["review_note"] = note
        changes.append(f"{decision.upper():4} {r['item_kind']:8} {r['item_id']}")
    for c in changes:
        print(c)
    print(f"\nsummary: {len(changes)} decisions, {errors} errors ({'APPLY' if apply else 'DRY RUN, nothing written'})")
    if errors:
        print("Fix the sheet and run again. Nothing was written.")
        return 1
    if apply and changes:
        for path, doc, header in docs.values():
            path.write_text(header + yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")
        print("Written. Next:  python -m scripts.v2.kg_lint")
    return 0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", type=Path, default=CSV_PATH)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--reviewer", default="N. Rahul")
    a = ap.parse_args()
    sys.exit(run(a.csv, KG, a.reviewer, a.apply))


if __name__ == "__main__":
    main()
