# ruff: noqa: E501
"""Lint the knowledge graph -> reports/v2_kg_lint.json (CC-4).

Checks: every legal/kg/v1/*.yaml validates against legal/kg/schema.json; every provenance.quote is an exact
substring of the extracted text of the source it names (matched by sha256 in legal/sources/INDEX.csv);
no dangling edges; no duplicate ids; the loader's own fail-fast checks pass. Exit code 1 if anything fails.
Usage:  python -m scripts.v2.kg_lint
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent.parent
KG = ROOT / "legal" / "kg" / "v1"
OUT = ROOT / "reports" / "v2_kg_lint.json"


def source_texts() -> dict[str, str]:
    """sha256 of a source file -> its extracted text."""
    with (ROOT / "legal" / "sources" / "INDEX.csv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    out = {}
    for r in rows:
        path = ROOT / "legal" / "sources" / "text" / Path(r["file"]).stem / "text.txt"
        if path.exists():
            out[r["sha256"]] = path.read_text(encoding="utf-8")
    return out


def lint() -> dict:
    schema = json.loads((ROOT / "legal" / "kg" / "schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    texts = source_texts()
    schema_errors, quote_failures, ids, edges = [], [], Counter(), []
    nodes_by_type, verified = Counter(), Counter()
    for path in sorted(KG.glob("*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        schema_errors += [f"{path.name}: {'/'.join(map(str, e.path)) or '.'}: {e.message[:160]}" for e in validator.iter_errors(doc)]
        for n in doc.get("nodes", []):
            ids[n["id"]] += 1
            nodes_by_type[n["type"]] += 1
        edges += doc.get("edges", [])
        for item in doc.get("nodes", []) + doc.get("edges", []):
            prov = item.get("provenance")
            if not prov:
                continue
            verified[prov.get("verified", "?")] += 1
            name = item.get("id") or f"{item['from']} -{item['rel']}-> {item['to']}"
            text = texts.get(prov.get("sha256", ""))
            if text is None:
                quote_failures.append(f"{name}: no extracted text for sha256 {prov.get('sha256', '')[:12]}")
            elif prov.get("quote") not in text:
                quote_failures.append(f"{name}: quote is not an exact substring of the source text")
    duplicates = sorted(i for i, c in ids.items() if c > 1)
    dangling = sorted(f"{e['from']} -{e['rel']}-> {e['to']}" for e in edges if e["from"] not in ids or e["to"] not in ids)
    loader_error = None
    try:
        from backend.app.kg.load import load_graph

        load_graph()
    except Exception as exc:  # noqa: BLE001
        loader_error = str(exc)
    report = {
        "nodes_by_type": dict(nodes_by_type), "edges_by_rel": dict(Counter(e["rel"] for e in edges)),
        "provenance_verified": dict(verified), "schema_errors": schema_errors, "quote_failures": quote_failures,
        "duplicate_ids": duplicates, "dangling_edges": dangling, "loader_error": loader_error,
        "related_to_status": dict(Counter(e.get("status") for e in edges if e["rel"] == "RELATED_TO")),
    }
    report["ok"] = not (schema_errors or quote_failures or duplicates or dangling or loader_error)
    return report


def main() -> None:
    report = lint()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("ok", "nodes_by_type", "edges_by_rel", "provenance_verified")}, indent=1))
    for k in ("schema_errors", "quote_failures", "duplicate_ids", "dangling_edges", "loader_error"):
        if report[k]:
            print(k, report[k][:10] if isinstance(report[k], list) else report[k])
    sys.exit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
