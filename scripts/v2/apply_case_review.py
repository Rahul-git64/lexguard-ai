# ruff: noqa: E501
"""Apply the human decisions in docs/v2/CASE_REVIEW.csv to data/cases/ (CC-3b).

    python -m scripts.v2.apply_case_review            # DRY RUN: validates and prints what would change
    python -m scripts.v2.apply_case_review --apply    # writes the files

Per row (column `approve`):
  yes   -> meta.json with status "verified", verified_by = reviewer, verification "checked_by_team".
           outcome_quote = the sheet's operative_quote (OCR text kept exactly as it is in text.txt).
           penalty = penalty_corrected if you filled it in, else the OCR penalty_quote.
           Needs at least one id in proposed_clause_types OR proposed_dark_patterns (known ids); otherwise
           the row is refused.
  no    -> status "withdrawn", withdrawn_reason = your reviewer_note (or a default text).
  blank -> untouched.
Anything else in `approve` is an error. Nothing is written if any row has an error.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

from backend.app.api.v2.mapping import CLAUSE_TYPES
from scripts.v2.build_case_meta import respondent_from_title

ROOT = Path(__file__).resolve().parent.parent.parent
CSV_PATH = ROOT / "docs" / "v2" / "CASE_REVIEW.csv"
CASES_DIR = ROOT / "data" / "cases"
KNOWN_TYPES = {cid for cid, _, _ in CLAUSE_TYPES} - {"other_concern"}
DARK_YAML = ROOT / "legal" / "kg" / "v1" / "dark_patterns.yaml"
KNOWN_DARK = {n["id"] for n in yaml.safe_load(DARK_YAML.read_text(encoding="utf-8"))["nodes"]}
DEFAULT_NO_NOTE = "Rejected by the reviewer (no note given)."


def _rx(phrase: str) -> str:
    return r"\s+".join(re.escape(t) for t in phrase.split())


def verbatim(quote: str, text: str) -> str | None:
    """The quote as it appears in text.txt. Exact match first; else whitespace-insensitive (Excel may
    change line breaks) and the original spelling is restored from text.txt. None if not found."""
    q = quote.replace("\r\n", "\n").strip()
    if q and q in text:
        return q
    if not q:
        return None
    m = re.search(_rx(q), text)
    return text[m.start():m.end()] if m else None


def plan_row(row: dict[str, str], cases_dir: Path, reviewer: str, today: str) -> tuple[str, dict | None, str]:
    """-> (action, meta dict or None, message). action in skip | verified | withdrawn | error."""
    cid = row["case_id"]
    folder = cases_dir / cid
    approve = (row.get("approve") or "").strip().lower()
    if approve == "":
        return "skip", None, "no decision yet"
    if approve not in ("yes", "no"):
        return "error", None, f"approve must be yes, no or blank, got {approve!r}"
    if not folder.is_dir():
        return "error", None, "case folder not found"
    src = folder / ("meta.json" if (folder / "meta.json").exists() else "meta.draft.json")
    base = json.loads(src.read_text(encoding="utf-8"))
    keep = ["case_id", "title", "forum", "forum_type", "date", "case_number", "original_file", "source_url",
            "retrieved_on", "sha256", "licence_note", "language"]
    meta: dict = {k: base.get(k) for k in keep if k in base}
    meta["original_in_git"] = False
    if approve == "no":
        meta.update(status="withdrawn", verified_by=reviewer, verified_on=today,
                    withdrawn_reason=(row.get("reviewer_note") or "").strip() or DEFAULT_NO_NOTE)
        return "withdrawn", meta, "withdrawn"
    # approve == yes
    text = (folder / "text.txt").read_text(encoding="utf-8")
    quote = verbatim(row.get("operative_quote", ""), text)
    if not quote or len(quote) < 10:
        return "error", None, "operative_quote is empty or not found in text.txt; fix the sheet or answer no"
    types = [t.strip() for t in re.split(r"[;,]", row.get("proposed_clause_types", "")) if t.strip()]
    darks = [t.strip() for t in re.split(r"[;,]", row.get("proposed_dark_patterns", "")) if t.strip()]
    if not types and not darks:
        return "error", None, ("approve=yes needs at least one id in proposed_clause_types or proposed_dark_patterns; "
                               "none fits this order. Answer no, or ask for a new tag")
    bad = [t for t in types if t not in KNOWN_TYPES]
    if bad:
        return "error", None, f"unknown clause type id(s): {bad}"
    bad = [t for t in darks if t not in KNOWN_DARK]
    if bad:
        return "error", None, f"unknown dark pattern id(s): {bad}"
    penalty_q = verbatim(row.get("penalty_quote", ""), text) if row.get("penalty_quote", "").strip() else None
    if row.get("penalty_quote", "").strip() and penalty_q is None:
        return "error", None, "penalty_quote not found in text.txt"
    corrected = (row.get("penalty_corrected") or "").strip()
    penalty = corrected or penalty_q
    parties = base.get("parties") or {
        "complainant": ["Central Consumer Protection Authority"],
        "respondent": respondent_from_title(base.get("title", "")), "individuals_initialised": False}
    meta.update(
        parties=parties,
        outcome=("The order directs the respondent to pay a penalty (see penalty and outcome_quote)." if penalty
                 else "The order issues directions or closes the matter without a penalty (see outcome_quote)."),
        outcome_quote=quote, penalty=penalty, statute_ids=base.get("statute_ids", []), clause_types=types,
        **({"dark_patterns": darks} if darks else {}),
        status="verified", verified_by=reviewer, verified_on=today, verification="checked_by_team")
    return "verified", meta, "verified"


def run(csv_path: Path, cases_dir: Path, reviewer: str, apply: bool, schema_path: Path | None = None) -> int:
    schema = json.loads((schema_path or cases_dir / "schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    with csv_path.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    today = date.today().isoformat()
    plans, errors = [], 0
    for row in rows:
        action, meta, msg = plan_row(row, cases_dir, reviewer, today)
        if meta is not None:
            problems = [f"{'/'.join(map(str, e.path)) or '.'}: {e.message}" for e in validator.iter_errors(meta)]
            if problems:
                action, msg = "error", "meta would not validate: " + "; ".join(problems[:3])
        if action == "error":
            errors += 1
        plans.append((row["case_id"], action, meta, msg))
        if action != "skip":
            print(f"{action.upper():10} {row['case_id']}: {msg}")
    counts = {a: sum(1 for p in plans if p[1] == a) for a in ("verified", "withdrawn", "skip", "error")}
    print(f"\nsummary: {counts}  ({'APPLY' if apply else 'DRY RUN, nothing written'})")
    if errors:
        print("Errors found: fix the sheet and run again. Nothing was written.")
        return 1
    if apply:
        for cid, _action, meta, _ in plans:
            if meta is None:
                continue
            (cases_dir / cid / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        index = cases_dir / "INDEX.csv"
        if index.exists():
            with index.open(encoding="utf-8", newline="") as fh:
                idx_rows = list(csv.DictReader(fh))
            status = {cid: a for cid, a, m, _ in plans if m is not None}
            for r in idx_rows:
                if r["case_id"] in status:
                    r["status"] = status[r["case_id"]]
            with index.open("w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(idx_rows[0].keys()))
                w.writeheader()
                w.writerows(idx_rows)
        print("Written. Next:  python -m scripts.v2.data_inventory")
    return 0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", type=Path, default=CSV_PATH)
    ap.add_argument("--apply", action="store_true", help="write meta.json files (default is a dry run)")
    ap.add_argument("--reviewer", default="N. Rahul")
    a = ap.parse_args()
    sys.exit(run(a.csv, CASES_DIR, a.reviewer, a.apply))


if __name__ == "__main__":
    main()
