# ruff: noqa: E501
"""Ingest files the human downloaded by hand (CC-3).

The human drops files in `data/inbox/` and adds one row per file to `data/inbox/manifest.csv`:

    filename,source_url,retrieved_on,kind,notes

kind  = statute | case | terms
notes = optional `key=value` pairs separated by `|`, e.g.
        case_id=ccpa-2025-axelia-pharmeasy|title=...|forum=Central Consumer Protection Authority|
        forum_type=regulator_order|date=2025-11-20|case_number=...|licence=...|instrument=...

What happens
  statute -> legal/sources/<file>, text in legal/sources/text/, row in legal/sources/INDEX.csv
  case    -> data/cases/<case_id>/{original.*, text.txt, extraction.json, meta.draft.json},
             row in data/cases/INDEX.csv. `meta.draft.json` holds only provenance and what the
             notes gave; a reviewer completes it into `meta.json` (outcome, outcome_quote,
             parties, statute_ids, clause_types ...) from the document itself.
  terms   -> data/raw/terms/<file> (git-ignored), row in data/terms_index.csv (tracked: url + sha256)

Usage:  python scripts/v2/ingest_manual.py [--inbox data/inbox] [--dry-run]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
from datetime import date
from pathlib import Path

from scripts.v2.extract_case_text import write_outputs

ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_LICENCE = "Terms of use of the source site not yet confirmed by a human (see docs/v2/SOURCES_V2.md)."
CASE_ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)+$")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_notes(notes: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for part in notes.split("|"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def _append_csv(path: Path, header: list[str], row: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, str]] = []
    if path.exists():
        with path.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
    key = header[0]
    rows = [r for r in rows if r[key] != str(row[key])] + [{h: str(row.get(h, "")) for h in header}]
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=header)
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r[key]))


def ingest_statute(src: Path, row: dict[str, str], notes: dict[str, str]) -> str:
    dest = ROOT / "legal" / "sources" / src.name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    text_dir = ROOT / "legal" / "sources" / "text" / dest.stem
    if dest.suffix.lower() in (".pdf", ".html", ".htm"):
        write_outputs(dest, text_dir)
    _append_csv(ROOT / "legal" / "sources" / "INDEX.csv",
                ["file", "instrument", "source_url", "retrieved_on", "sha256", "current_version", "licence_note", "notes"],
                {"file": dest.name, "instrument": notes.get("instrument", ""), "source_url": row["source_url"],
                 "retrieved_on": row["retrieved_on"], "sha256": sha256_file(dest),
                 "current_version": notes.get("current_version", "unknown"),
                 "licence_note": notes.get("licence", DEFAULT_LICENCE), "notes": row.get("notes", "")})
    return f"legal/sources/{dest.name}"


def ingest_case(src: Path, row: dict[str, str], notes: dict[str, str]) -> str:
    case_id = notes.get("case_id", "")
    if not CASE_ID_RE.match(case_id):
        raise SystemExit(f"{src.name}: notes must contain case_id=<lowercase-slug-with-dashes>")
    folder = ROOT / "data" / "cases" / case_id
    folder.mkdir(parents=True, exist_ok=True)
    original = folder / f"original{src.suffix.lower()}"
    shutil.copy2(src, original)
    info = write_outputs(original, folder)
    draft = {
        "case_id": case_id,
        "title": notes.get("title", ""), "forum": notes.get("forum", ""),
        "forum_type": notes.get("forum_type", ""), "date": notes.get("date", ""),
        "case_number": notes.get("case_number") or None,
        "original_file": original.name, "source_url": row["source_url"], "retrieved_on": row["retrieved_on"],
        "sha256": sha256_file(original), "licence_note": notes.get("licence", DEFAULT_LICENCE),
        "language": "en", "status": "collected", "verified_by": "PENDING",
        "TODO": ["parties", "outcome", "outcome_quote", "statute_ids", "clause_types"],
        "extraction": info,
    }
    (folder / "meta.draft.json").write_text(json.dumps(draft, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _append_csv(ROOT / "data" / "cases" / "INDEX.csv", ["case_id", "title", "forum", "date", "sha256", "status"],
                {"case_id": case_id, "title": draft["title"], "forum": draft["forum"], "date": draft["date"],
                 "sha256": draft["sha256"], "status": "draft (meta.draft.json)"})
    return f"data/cases/{case_id}/"


def ingest_terms(src: Path, row: dict[str, str], notes: dict[str, str]) -> str:
    dest = ROOT / "data" / "raw" / "terms" / src.name  # data/raw/ is git-ignored
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    _append_csv(ROOT / "data" / "terms_index.csv",
                ["file", "service", "source_url", "retrieved_on", "sha256", "licence_note"],
                {"file": dest.name, "service": notes.get("service", ""), "source_url": row["source_url"],
                 "retrieved_on": row["retrieved_on"], "sha256": sha256_file(dest),
                 "licence_note": notes.get("licence", "Company terms; kept for evaluation only, not published")})
    return f"data/raw/terms/{dest.name} (git-ignored)"


HANDLERS = {"statute": ingest_statute, "case": ingest_case, "terms": ingest_terms}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inbox", type=Path, default=ROOT / "data" / "inbox")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    manifest = args.inbox / "manifest.csv"
    if not manifest.exists():
        raise SystemExit(f"{manifest} not found. See docs/v2/HUMAN_DOWNLOADS.md")
    with manifest.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    for row in rows:
        src = args.inbox / row["filename"]
        problems = []
        if not src.exists():
            problems.append("file missing")
        if row["kind"] not in HANDLERS:
            problems.append(f"unknown kind {row['kind']!r}")
        try:
            date.fromisoformat(row["retrieved_on"])
        except ValueError:
            problems.append("retrieved_on must be YYYY-MM-DD")
        if not row["source_url"].startswith("http"):
            problems.append("source_url must be a URL")
        if problems:
            print(f"SKIP {row['filename']}: {', '.join(problems)}")
            continue
        if args.dry_run:
            print(f"OK   {row['filename']} -> {row['kind']}")
            continue
        where = HANDLERS[row["kind"]](src, row, parse_notes(row.get("notes", "")))
        print(f"DONE {row['filename']} -> {where}")


if __name__ == "__main__":
    main()
