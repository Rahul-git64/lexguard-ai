# ruff: noqa: E501
"""CC-3b: the review sheet is faithful to text.txt, and apply_case_review behaves (on a temp copy)."""

from __future__ import annotations

import csv
import json
import re
import shutil
from pathlib import Path

import pytest
import yaml

from backend.app.api.v2.mapping import CLAUSE_TYPES
from scripts.v2 import apply_case_review as apply_mod

ROOT = Path(__file__).resolve().parent.parent.parent
CSV_PATH = ROOT / "docs" / "v2" / "CASE_REVIEW.csv"
CASES = ROOT / "data" / "cases"
COLUMNS = ["case_id", "title", "date", "in_scope", "proposed_clause_types", "proposed_dark_patterns",
           "operative_quote", "penalty_quote", "penalty_corrected", "approve", "notes", "reviewer_note"]
KNOWN = {cid for cid, _, _ in CLAUSE_TYPES}
KNOWN_DARK = {n["id"] for n in yaml.safe_load((ROOT / "legal" / "kg" / "v1" / "dark_patterns.yaml").read_text(encoding="utf-8"))["nodes"]}


def _rows() -> list[dict[str, str]]:
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


ROWS = _rows()


def test_sheet_has_one_row_per_case_and_all_columns() -> None:
    folders = sorted(p.name for p in CASES.iterdir() if p.is_dir())
    assert [r["case_id"] for r in ROWS] == folders
    assert list(ROWS[0].keys()) == COLUMNS


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["case_id"])
def test_every_quote_is_an_exact_substring_of_text(row: dict[str, str]) -> None:
    text = (CASES / row["case_id"] / "text.txt").read_text(encoding="utf-8")
    assert row["operative_quote"] and row["operative_quote"] in text, "operative_quote must be verbatim"
    if row["penalty_quote"]:
        assert row["penalty_quote"] in text, "penalty_quote must be verbatim"


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["case_id"])
def test_row_values_are_valid(row: dict[str, str]) -> None:
    assert row["in_scope"] in ("yes", "partial", "no")
    assert row["approve"] in ("", "yes", "no")
    for t in filter(None, (x.strip() for x in row["proposed_clause_types"].split(","))):
        assert t in KNOWN, t
    for t in filter(None, (x.strip() for x in row["proposed_dark_patterns"].split(","))):
        assert t in KNOWN_DARK, t
    assert row["notes"].strip(), "every row needs a note explaining the proposal"


@pytest.mark.parametrize("row", [r for r in ROWS if r["proposed_dark_patterns"]], ids=lambda r: r["case_id"])
def test_dark_pattern_evidence_is_verbatim(row: dict[str, str]) -> None:
    text = " ".join((CASES / row["case_id"] / "text.txt").read_text(encoding="utf-8").split())
    quotes = re.findall(r'"([^"]{20,})"', row["notes"].split("Dark-pattern evidence", 1)[1])
    assert quotes, "a proposed dark pattern needs a verbatim evidence quote in notes"
    for q in quotes:
        assert q in text, f"evidence quote not in the order: {q[:60]}"


def test_no_row_is_pre_approved_by_the_script() -> None:
    # decisions belong to the human; the generator must leave these columns empty
    from scripts.v2 import build_case_review

    for r in build_case_review.build():
        assert r["approve"] == "" and r["penalty_corrected"] == "" and r["reviewer_note"] == ""


# --------------------------------------------------------------------------- apply script on a temp copy
def _make_workspace(tmp_path: Path, decisions: dict[str, dict[str, str]]) -> tuple[Path, Path]:
    cases = tmp_path / "cases"
    cases.mkdir()
    shutil.copy2(CASES / "schema.json", cases / "schema.json")
    rows = []
    for row in ROWS:
        cid = row["case_id"]
        if cid not in decisions:
            continue
        shutil.copytree(CASES / cid, cases / cid, ignore=shutil.ignore_patterns("original.*"))
        rows.append({**row, **decisions[cid]})
    sheet = tmp_path / "sheet.csv"
    with sheet.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    return sheet, cases


def test_dry_run_writes_nothing_and_apply_writes_valid_files(tmp_path: Path, capsys) -> None:
    yes_id, no_id, blank_id = "ccpa-2025-axelia-pharmeasy", "ccpa-2025-zepto", "ccpa-2026-physicswallah"
    sheet, cases = _make_workspace(tmp_path, {
        yes_id: {"approve": "yes", "penalty_corrected": "Rs. 2,00,000"},
        no_id: {"approve": "no", "reviewer_note": "Not about contract terms."},
        blank_id: {"approve": ""},
    })
    before = {p: p.read_text(encoding="utf-8") for p in cases.rglob("meta*.json")}

    assert apply_mod.run(sheet, cases, "N. Rahul", apply=False, schema_path=cases / "schema.json") == 0
    after_dry_run = {p: p.read_text(encoding="utf-8") for p in cases.rglob("meta*.json")}
    assert after_dry_run == before, "dry run changed files"

    assert apply_mod.run(sheet, cases, "N. Rahul", apply=True, schema_path=cases / "schema.json") == 0
    yes = json.loads((cases / yes_id / "meta.json").read_text(encoding="utf-8"))
    assert yes["status"] == "verified" and yes["verified_by"] == "N. Rahul"
    assert yes["verification"] == "checked_by_team" and yes["penalty"] == "Rs. 2,00,000"
    text = (cases / yes_id / "text.txt").read_text(encoding="utf-8")
    assert yes["outcome_quote"] in text, "the OCR quote is kept as it is in text.txt"
    no = json.loads((cases / no_id / "meta.json").read_text(encoding="utf-8"))
    assert no["status"] == "withdrawn" and no["withdrawn_reason"] == "Not about contract terms."
    blank_meta = cases / blank_id / "meta.json"
    if blank_meta in before:
        assert blank_meta.read_text(encoding="utf-8") == before[blank_meta]
    else:
        assert not blank_meta.exists()


def test_penalty_defaults_to_the_ocr_quote(tmp_path: Path) -> None:
    cid = "ccpa-2026-mcafee"
    sheet, cases = _make_workspace(tmp_path, {cid: {"approve": "yes"}})
    assert apply_mod.run(sheet, cases, "N. Rahul", apply=True, schema_path=cases / "schema.json") == 0
    meta = json.loads((cases / cid / "meta.json").read_text(encoding="utf-8"))
    assert meta["penalty"] == "penalty of =1,00,000"


def test_approve_yes_without_a_clause_type_is_refused(tmp_path: Path, capsys) -> None:
    cid = "ccpa-2024-indigo-interglobe"  # no clause type and no dark pattern in the sheet
    sheet, cases = _make_workspace(tmp_path, {cid: {"approve": "yes"}})
    before = {p: p.read_bytes() for p in (cases / cid).iterdir()}  # the copied folder may already hold a reviewed meta.json
    assert apply_mod.run(sheet, cases, "N. Rahul", apply=True, schema_path=cases / "schema.json") == 1
    assert "proposed_dark_patterns" in capsys.readouterr().out
    assert {p: p.read_bytes() for p in (cases / cid).iterdir()} == before, "nothing may be written when a row has an error"


def test_bad_values_and_edited_quotes(tmp_path: Path) -> None:
    sheet, cases = _make_workspace(tmp_path, {"ccpa-2025-axelia-pharmeasy": {"approve": "maybe"}})
    assert apply_mod.run(sheet, cases, "N. Rahul", apply=False, schema_path=cases / "schema.json") == 1
    # Excel replaces line breaks with spaces: the original spelling is restored from text.txt
    text = (CASES / "ccpa-2025-axelia-pharmeasy" / "text.txt").read_text(encoding="utf-8")
    quote = next(r for r in ROWS if r["case_id"] == "ccpa-2025-axelia-pharmeasy")["operative_quote"]
    assert apply_mod.verbatim(" ".join(quote.split()), text) == quote
    assert apply_mod.verbatim("this sentence is not in the order", text) is None


def test_a_dark_pattern_alone_is_enough_to_approve(tmp_path: Path) -> None:
    cid = "ccpa-2026-physicswallah"  # no clause type, three dark patterns
    sheet, cases = _make_workspace(tmp_path, {cid: {"approve": "yes"}})
    assert apply_mod.run(sheet, cases, "N. Rahul", apply=True, schema_path=cases / "schema.json") == 0
    meta = json.loads((cases / cid / "meta.json").read_text(encoding="utf-8"))
    assert meta["clause_types"] == [] and meta["dark_patterns"] == ["basket_sneaking", "confirm_shaming", "forced_action"]
    assert meta["status"] == "verified"


def test_unknown_dark_pattern_is_refused(tmp_path: Path, capsys) -> None:
    cid = "ccpa-2026-physicswallah"
    sheet, cases = _make_workspace(tmp_path, {cid: {"approve": "yes", "proposed_dark_patterns": "basket_sneaking,made_up"}})
    assert apply_mod.run(sheet, cases, "N. Rahul", apply=True, schema_path=cases / "schema.json") == 1
    assert "unknown dark pattern" in capsys.readouterr().out
