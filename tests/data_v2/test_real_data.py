"""CC-3 data tests: every stored case and instrument has valid, traceable provenance."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from scripts.v2 import data_inventory, fetch_official, ingest_manual

ROOT = Path(__file__).resolve().parent.parent.parent
CASE_FOLDERS = sorted(p for p in (ROOT / "data" / "cases").iterdir() if p.is_dir())
CASE_METAS = [p / "meta.json" for p in CASE_FOLDERS if (p / "meta.json").exists()]
SCHEMA = json.loads((ROOT / "data" / "cases" / "schema.json").read_text(encoding="utf-8"))


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def test_there_are_cases_with_metadata() -> None:
    assert CASE_FOLDERS, "no case folders"
    assert CASE_METAS, "no meta.json at all"


@pytest.mark.parametrize("meta_path", CASE_METAS, ids=lambda p: p.parent.name)
def test_meta_validates_against_schema(meta_path: Path) -> None:
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    errors = list(Draft202012Validator(SCHEMA, format_checker=FormatChecker()).iter_errors(meta))
    assert not errors, [f"{list(e.path)}: {e.message}" for e in errors[:5]]
    assert meta["case_id"] == meta_path.parent.name
    assert meta["status"] in ("collected", "verified", "withdrawn")


@pytest.mark.parametrize("meta_path", CASE_METAS, ids=lambda p: p.parent.name)
def test_quotes_and_hash_trace_back_to_the_files(meta_path: Path) -> None:
    folder = meta_path.parent
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    text = (folder / "text.txt").read_text(encoding="utf-8")
    if meta["status"] != "withdrawn":
        assert _flat(meta["outcome_quote"]) in _flat(text), "outcome_quote is not in text.txt"
    for kp in meta.get("key_passages", []):
        assert text[kp["char_start"]:kp["char_end"]] == kp["text"]
    if meta.get("penalty") and meta["status"] == "collected":
        # a human may correct OCR errors when marking a case `verified`; until then it is the OCR text
        assert meta["penalty"] in meta["outcome_quote"], "penalty must be written as in the quote"
    original = folder / meta["original_file"]
    if original.exists():
        assert ingest_manual.sha256_file(original) == meta["sha256"]
    else:
        assert meta["original_in_git"] is False, "original missing although original_in_git is true"


@pytest.mark.parametrize("folder", CASE_FOLDERS, ids=lambda p: p.name)
def test_every_case_folder_has_text_and_provenance(folder: Path) -> None:
    assert (folder / "text.txt").read_text(encoding="utf-8").strip(), "empty text.txt"
    assert (folder / "extraction.json").exists()
    info = json.loads((folder / ("meta.json" if (folder / "meta.json").exists() else "meta.draft.json"))
                      .read_text(encoding="utf-8"))
    for key in ("source_url", "retrieved_on", "sha256", "licence_note"):
        assert info.get(key), f"{key} missing"
    assert info["source_url"].startswith("https://")


def test_statute_index_matches_files() -> None:
    rows = list(csv.DictReader((ROOT / "legal" / "sources" / "INDEX.csv").open(encoding="utf-8", newline="")))
    assert rows
    for r in rows:
        path = ROOT / "legal" / "sources" / r["file"]
        assert r["source_url"].startswith("https://") and r["retrieved_on"] and r["licence_note"]
        assert r["current_version"] in ("unknown", "yes", "no")
        if path.exists():
            assert ingest_manual.sha256_file(path) == r["sha256"], r["file"]
        else:
            assert "legal/sources/*.pdf" in (ROOT / ".gitignore").read_text(encoding="utf-8")


def test_inventory_runs_and_reports_no_problems() -> None:
    report = data_inventory.build()
    assert {"statute_instruments", "cases", "company_terms", "automated_fetches"} <= set(report)
    assert report["cases"]["with_problems"] == []  # type: ignore[index]
    assert report["statute_instruments"]["count"] >= 1  # type: ignore[index]


def test_fetch_policy_refuses_manual_only_and_non_https() -> None:
    for url in ("https://www.indiacode.nic.in/x.pdf", "https://e-jagriti.gov.in/search",
                "https://www.rbi.org.in/a", "http://consumeraffairs.gov.in/a.pdf"):
        with pytest.raises(fetch_official.Refused):
            fetch_official.check_policy(url)


def test_ingest_notes_parser() -> None:
    notes = ingest_manual.parse_notes("case_id=a-b-1|title=X v Y|forum_type=regulator_order")
    assert notes == {"case_id": "a-b-1", "title": "X v Y", "forum_type": "regulator_order"}
