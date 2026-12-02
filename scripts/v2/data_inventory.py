# ruff: noqa: E501
"""Inventory of the v2 real-data stores -> reports/v2_data_inventory.json (CC-3).

Every count reported in docs/STATUS files comes from this file. Checks, per case folder:
meta.json validates against data/cases/schema.json; `outcome_quote` and every key passage are
substrings of text.txt; sha256 of the original matches; required files exist.
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.v2.ingest_manual import sha256_file

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "reports" / "v2_data_inventory.json"


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def _csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def check_case(folder: Path, validator: Draft202012Validator) -> dict[str, object]:
    problems: list[str] = []
    meta_path = folder / "meta.json"
    result: dict[str, object] = {"case_id": folder.name, "problems": problems}
    if not meta_path.exists():
        result["state"] = "draft" if (folder / "meta.draft.json").exists() else "empty"
        return result
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    result.update(state=meta.get("status", "?"), forum_type=meta.get("forum_type"),
                  clause_types=meta.get("clause_types", []))
    problems += [f"schema: {'/'.join(map(str, e.path)) or '.'}: {e.message}" for e in validator.iter_errors(meta)]
    text_path, original = folder / "text.txt", folder / str(meta.get("original_file", "original.pdf"))
    if not text_path.exists():
        problems.append("text.txt missing")
    else:
        text = _flat(text_path.read_text(encoding="utf-8"))
        if meta.get("outcome_quote") and _flat(meta["outcome_quote"]) not in text:
            problems.append("outcome_quote is not a substring of text.txt")
        full = text_path.read_text(encoding="utf-8")
        for i, kp in enumerate(meta.get("key_passages", [])):
            if full[kp["char_start"]:kp["char_end"]] != kp["text"]:
                problems.append(f"key_passages[{i}] does not match text.txt[char_start:char_end]")
    if not original.exists():
        if meta.get("original_in_git", True):
            problems.append("original file missing")
    elif sha256_file(original) != meta.get("sha256"):
        problems.append("sha256 does not match the original file")
    return result


def build() -> dict[str, object]:
    schema = json.loads((ROOT / "data" / "cases" / "schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    folders = sorted(p for p in (ROOT / "data" / "cases").iterdir() if p.is_dir())
    cases = [check_case(f, validator) for f in folders]
    states = Counter(str(c.get("state")) for c in cases)
    by_type = Counter(t for c in cases if c.get("state") in ("collected", "verified")
                      for t in c.get("clause_types", []))  # type: ignore[union-attr]
    by_forum = Counter(str(c.get("forum_type")) for c in cases if c.get("state") in ("collected", "verified"))
    statutes = _csv_rows(ROOT / "legal" / "sources" / "INDEX.csv")
    terms = _csv_rows(ROOT / "data" / "terms_index.csv")
    log = ROOT / "data" / "catalogs" / "fetch_log.jsonl"
    fetch_logs = [json.loads(ln) for ln in log.read_text(encoding="utf-8").splitlines() if ln.strip()] if log.exists() else []
    return {
        "statute_instruments": {"count": len(statutes),
                                "current_version": dict(Counter(r.get("current_version", "") for r in statutes)),
                                "missing_sha256": [r["file"] for r in statutes if not r.get("sha256")]},
        "cases": {"folders": len(cases), "by_state": dict(states), "collected_or_verified_by_clause_type": dict(by_type),
                  "collected_or_verified_by_forum_type": dict(by_forum),
                  "with_problems": [{"case_id": c["case_id"], "problems": c["problems"]} for c in cases if c["problems"]]},
        "company_terms": {"count": len(terms), "missing_sha256": [r["file"] for r in terms if not r.get("sha256")]},
        "automated_fetches": {"count": len(fetch_logs), "by_http_status": dict(Counter(str(r["http_status"]) for r in fetch_logs))},
    }


if __name__ == "__main__":
    report = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
