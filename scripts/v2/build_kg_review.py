# ruff: noqa: E501
"""Build docs/v2/KG_REVIEW.csv: one row per reviewable knowledge-graph item (CC-4).

Rows: every node and legal edge that carries provenance (quote + source), every RELATED_TO proposal,
and every clause type that has its own templates. Columns `approve` and `reviewer_note` are for the human.
Refuses to overwrite the sheet once the reviewer has typed in it.
Usage:  python -m scripts.v2.build_kg_review
"""

from __future__ import annotations

import csv
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
KG = ROOT / "legal" / "kg" / "v1"
OUT = ROOT / "docs" / "v2" / "KG_REVIEW.csv"
COLUMNS = ["item_kind", "item_id", "type", "kg_file", "what", "quote", "source_file", "source_url", "current",
           "approve", "reviewer_note"]


def edge_id(e: dict) -> str:
    return f"{e['from']}|{e['rel']}|{e['to']}"


def build() -> list[dict[str, str]]:
    with (ROOT / "legal" / "sources" / "INDEX.csv").open(encoding="utf-8", newline="") as fh:
        by_sha = {r["sha256"]: r["file"] for r in csv.DictReader(fh)}
    rows: list[dict[str, str]] = []
    for path in sorted(KG.glob("*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for n in doc.get("nodes", []):
            prov = n.get("provenance")
            if prov:
                what = n.get("title") or n.get("name") or n.get("description", "")
                if n["type"] == "Provision":
                    what = f"{n['ref']}: {n['title']}. Plain English: {n['plain_english']}"
                rows.append({"item_kind": "node", "item_id": n["id"], "type": n["type"], "kg_file": path.name, "what": what,
                             "quote": prov["quote"], "source_file": by_sha.get(prov.get("sha256", ""), "?"),
                             "source_url": prov["source_url"], "current": prov.get("verified", "pending")})
            elif n["type"] == "ClauseType" and not n.get("fallback"):
                rows.append({"item_kind": "template", "item_id": n["id"], "type": "ClauseType templates", "kg_file": path.name,
                             "what": "Plain-English steps, before-signing, if-signed and negotiation templates (read them in clause_types.yaml).",
                             "quote": "", "source_file": "", "source_url": "", "current": n.get("template_reviewed_by", "PENDING")})
        for e in doc.get("edges", []):
            prov = e.get("provenance")
            if e["rel"] == "RELATED_TO":
                rows.append({"item_kind": "edge", "item_id": edge_id(e), "type": "RELATED_TO", "kg_file": path.name,
                             "what": e.get("rationale", ""), "quote": "", "source_file": "", "source_url": "",
                             "current": e.get("status", "proposal")})
            elif prov:
                what = e.get("rationale") or prov.get("notes", "")
                if e.get("value_limit"):
                    vl = e["value_limit"]
                    what = f"Value band: above {vl.get('gt_inr', 0):,.0f} / up to {vl.get('lte_inr', 'no limit')} INR [{vl['provision_id']}]. " + what
                rows.append({"item_kind": "edge", "item_id": edge_id(e), "type": e["rel"], "kg_file": path.name, "what": what,
                             "quote": prov["quote"], "source_file": by_sha.get(prov.get("sha256", ""), "?"),
                             "source_url": prov["source_url"], "current": prov.get("verified", "pending")})
    for r in rows:
        r.update(approve="", reviewer_note="")
    return rows


def main() -> None:
    if OUT.exists():
        with OUT.open(encoding="utf-8-sig", newline="") as fh:
            if any(r.get("approve") or r.get("reviewer_note") for r in csv.DictReader(fh)):
                raise SystemExit(f"{OUT.name} already has reviewer input; not overwriting.")
    rows = build()
    with OUT.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} rows")


if __name__ == "__main__":
    main()
