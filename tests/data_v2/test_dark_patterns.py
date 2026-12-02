# ruff: noqa: E501
"""CC-3c: dark_patterns.yaml is faithful to the Guidelines text and valid against the KG schema."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator, FormatChecker

from backend.app.api.v2.mapping import CLAUSE_TYPES
from scripts.v2 import build_dark_patterns as bdp

ROOT = Path(__file__).resolve().parent.parent.parent
DOC = yaml.safe_load((ROOT / "legal" / "kg" / "v1" / "dark_patterns.yaml").read_text(encoding="utf-8"))
NODES = DOC["nodes"]
TEXT = (bdp.TEXT).read_text(encoding="utf-8")


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def _without_page_noise(s: str) -> str:
    for rx in bdp.PAGE_NOISE:
        s = rx.sub("", s)
    return _flat(s)


CLEAN = _without_page_noise(TEXT)


def test_validates_against_the_kg_schema() -> None:
    schema = json.loads((ROOT / "legal" / "kg" / "schema.json").read_text(encoding="utf-8"))
    errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(DOC))
    assert not errors, [e.message[:150] for e in errors[:3]]


def test_count_matches_the_text_not_an_assumption() -> None:
    annex = TEXT[TEXT.index("ANNEXURE 1"):]
    # independent count: definitional openers like  (7) "Bait and switch" means
    openers = re.findall(r"\(\s*(\d{1,2})\s*\)\s*[“\"][^”\"]+[”\"]\s+(?:means|mean|refers to)", annex)
    assert len(NODES) == len(openers) == 13
    assert [n["annexure_ref"] for n in NODES] == [f"Annexure 1, clause ({i})" for i in range(1, len(NODES) + 1)]


@pytest.mark.parametrize("node", NODES, ids=lambda n: n["id"])
def test_text_is_verbatim(node: dict) -> None:
    assert node["id"] == re.sub(r"[^a-z0-9]+", "_", node["name"].lower()).strip("_")
    assert f"“{node['name']}”" in TEXT
    assert node["definition"] in CLEAN, "definition must be a verbatim substring (page headers removed)"
    for ill in node["illustrations"]:
        assert ill in CLEAN, ill[:60]
    assert node["provenance"]["quote"] in TEXT, "provenance.quote must be an exact substring of text.txt"


def test_provenance_matches_the_source_index() -> None:
    row = next(r for r in csv.DictReader((ROOT / "legal" / "sources" / "INDEX.csv").open(encoding="utf-8", newline=""))
               if r["file"] == bdp.SOURCE_FILE)
    for n in NODES:
        p = n["provenance"]
        assert (p["source_url"], p["retrieved_on"], p["sha256"]) == (row["source_url"], row["retrieved_on"], row["sha256"])
        assert p["verified"] == "pending" and p["verified_by"] == "PENDING"


def test_related_to_edges_are_proposals_to_real_ids() -> None:
    ids = {n["id"] for n in NODES}
    clause_types = {cid for cid, _, _ in CLAUSE_TYPES}
    assert DOC["edges"]
    for e in DOC["edges"]:
        assert e["rel"] == "RELATED_TO" and e["status"] == "proposal" and e["rationale"]
        assert e["from"] in ids and e["to"] in clause_types


def test_case_schema_enum_matches_the_yaml() -> None:
    schema = json.loads((ROOT / "data" / "cases" / "schema.json").read_text(encoding="utf-8"))
    assert schema["properties"]["dark_patterns"]["items"]["enum"] == [n["id"] for n in NODES]
