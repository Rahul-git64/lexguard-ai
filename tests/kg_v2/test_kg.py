# ruff: noqa: E501
"""CC-4: knowledge graph integrity and deterministic guidance."""

from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

import pytest
import yaml

from backend.app.kg import guidance as G
from backend.app.kg.load import KGError, load_graph
from scripts.v2 import apply_kg_review, kg_lint
from tests.api_v2.conftest import validate

ROOT = Path(__file__).resolve().parent.parent.parent
KG_DIR = ROOT / "legal" / "kg" / "v1"
PRIORITY = ["auto_renewal_trap", "price_increase_on_renewal", "data_selling", "forced_arbitration",
            "one_sided_arbitrator", "class_action_waiver", "no_refunds", "unilateral_change"]
GRAPH = load_graph()
CLAUSE_TYPES = [n["id"] for n in GRAPH.of_type("ClauseType")]


def _finding(ct: str) -> dict:
    return {"finding_id": "f_t", "clause_type": ct, "title": "t", "severity": "high", "weight": 25,
            "clause_id": "c001", "quote": "q", "why": "w", "source": "model"}


def test_lint_passes() -> None:
    report = kg_lint.lint()
    assert report["ok"], {k: report[k] for k in ("schema_errors", "quote_failures", "dangling_edges", "loader_error")}


def _quoted_items() -> list[tuple[str, dict]]:
    out = []
    for path in sorted(KG_DIR.glob("*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        for item in doc.get("nodes", []) + doc.get("edges", []):
            if item.get("provenance"):
                out.append((item.get("id") or f"{item['from']}|{item['rel']}|{item['to']}", item["provenance"]))
    return out


TEXTS = kg_lint.source_texts()


@pytest.mark.parametrize(("item_id", "prov"), _quoted_items(), ids=lambda x: x if isinstance(x, str) else "")
def test_every_quote_is_an_exact_substring_and_pending(item_id: str, prov: dict) -> None:
    assert prov["quote"] in TEXTS[prov["sha256"]], item_id
    assert prov["source_url"].startswith("https://") and prov["retrieved_on"]
    assert prov["verified"] in ("pending", "checked_by_team", "checked_by_lawyer")


@pytest.mark.parametrize("ct", CLAUSE_TYPES)
@pytest.mark.parametrize("signed", ["not_yet", "already_signed", "unsure"])
def test_guidance_validates_against_the_contract(ct: str, signed: str) -> None:
    g = G.build_guidance(GRAPH, _finding(ct), signed=signed)
    validate(g, {"$ref": "#/components/schemas/Guidance"})
    assert g["stub"] is False


@pytest.mark.parametrize("ct", PRIORITY)
def test_priority_types_return_laws_or_the_honest_gap_note(ct: str) -> None:
    g = G.build_guidance(GRAPH, _finding(ct))
    if g["laws"]:
        assert g["possible_actions"], "laws without any forum"
        for law in g["laws"]:
            node = GRAPH.nodes[law["statute_id"]]
            assert law["verified"] == node["provenance"]["verified"]
            assert law["source_url"] == node["provenance"]["source_url"]
    else:
        assert g["note"].startswith(G.NO_LAW_NOTE) and g["possible_actions"] == []


def test_data_selling_is_an_honest_gap() -> None:
    g = G.build_guidance(GRAPH, _finding("data_selling"))
    assert g["laws"] == [] and "haven't collected the law text" in g["note"]


def test_auto_renewal_lists_the_rbi_emandate_paragraphs_first() -> None:  # CC-13
    laws = G.build_guidance(GRAPH, _finding("auto_renewal_trap"))["laws"]
    ids = [law["statute_id"] for law in laws]
    assert ids[:3] == ["RBI-EMANDATE-2026-P6-a", "RBI-EMANDATE-2026-P4-b", "RBI-EMANDATE-2026-P6-c"]
    assert {"CPA-2019-S2-47", "ECOM-2020-R4-9"} <= set(ids)  # the earlier links are kept
    assert "24 hours" in " ".join(GRAPH.nodes["RBI-EMANDATE-2026-P6-a"]["provenance"]["quote"].split())
    for law in laws[:3]:  # scope is stated, and nothing is marked verified
        assert "card, prepaid wallet or UPI" in law["plain_english"] and law["verified"] == "pending"
        assert "bank or UPI app" in law["plain_english"] and "NPCI" not in law["plain_english"]
        assert "Your right under RBI rules" in law["provision"]
        assert law["source_url"].startswith("https://rbidocs.rbi.org.in/")


def _forums(ct: str, value: float | None) -> list[str]:
    return [a["forum_id"] for a in G.build_guidance(GRAPH, _finding(ct), claim_value_inr=value)["possible_actions"]]


def test_value_limits_come_from_the_rules_text() -> None:
    assert "fifty lakh" in GRAPH.nodes["JR-2021-R3"]["provenance"]["quote"]
    assert "two crore" in " ".join(GRAPH.nodes["JR-2021-R4"]["provenance"]["quote"].split())
    assert "two crore" in " ".join(GRAPH.nodes["JR-2021-R5"]["provenance"]["quote"].split())


@pytest.mark.parametrize(("value", "expected"), [
    (5_000_000, "district-commission"),     # "does not exceed fifty lakh rupees" (rule 3)
    (20_000_000, "state-commission"),       # "exceeds fifty lakh but does not exceed two crore rupees" (rule 4)
    (20_000_001, "national-commission"),    # "exceeds two crore rupees" (rule 5)
])
def test_claim_value_picks_the_commission_level(value: float, expected: str) -> None:
    commissions = [f for f in _forums("auto_renewal_trap", value) if f.endswith("-commission")]
    assert commissions == [expected]


def test_unfair_contract_claims_use_their_own_limits() -> None:
    assert [f for f in _forums("unilateral_change", 100_000_000) if f.endswith("-commission")] == ["state-commission"]
    assert [f for f in _forums("unilateral_change", 100_000_001) if f.endswith("-commission")] == ["national-commission"]


def test_without_a_claim_value_all_levels_say_it_depends_on_the_amount() -> None:
    actions = G.build_guidance(GRAPH, _finding("auto_renewal_trap"))["possible_actions"]
    commissions = [a for a in actions if a["forum_id"].endswith("-commission")]
    assert len(commissions) == 3
    assert all("depends on the amount" in a["how_to_file"] for a in commissions)


def test_signed_switches_if_signed() -> None:
    before = G.build_guidance(GRAPH, _finding("auto_renewal_trap"), signed="not_yet")["if_signed"]
    after = G.build_guidance(GRAPH, _finding("auto_renewal_trap"), signed="already_signed")["if_signed"]
    assert before["immediate_steps"] != after["immediate_steps"]
    assert "can_be_avoided" in after and "can_be_avoided" not in before


def test_dark_pattern_guidelines_are_only_pending_related_guidelines() -> None:
    g = G.build_guidance(GRAPH, _finding("auto_renewal_trap"))
    assert g["related_guidelines"]
    assert all(r["label"] == G.PENDING_LABEL for r in g["related_guidelines"])
    law_ids = {law["statute_id"] for law in g["laws"]}
    assert not law_ids & {r["dark_pattern_id"] for r in g["related_guidelines"]}


def test_state_filter() -> None:
    edge = {"conditions": {"state": "Tamil Nadu"}}
    assert not G._state_ok(edge, None) and not G._state_ok(edge, "Kerala") and G._state_ok(edge, "tamil nadu")
    assert G._state_ok({}, None)


def test_only_verified_cases_are_returned(tmp_path: Path) -> None:
    cases = tmp_path / "cases"
    for cid, status in (("case-verified", "verified"), ("case-collected", "collected")):
        (cases / cid).mkdir(parents=True)
        (cases / cid / "meta.json").write_text(json.dumps({"case_id": cid, "status": status, "clause_types": ["auto_renewal_trap"]}), encoding="utf-8")
    (cases / "case-dark").mkdir()
    (cases / "case-dark" / "meta.json").write_text(json.dumps({"case_id": "case-dark", "status": "verified", "clause_types": [], "dark_patterns": ["subscription_trap"]}), encoding="utf-8")
    graph = load_graph(cases_dir=cases)
    ids = G.build_guidance(graph, _finding("auto_renewal_trap"))["related_case_ids"]
    assert ids == ["case-dark", "case-verified"]
    for cid in ("case-verified", "case-dark"):  # the same library with nothing verified returns nothing
        m = cases / cid / "meta.json"
        m.write_text(m.read_text(encoding="utf-8").replace('"verified"', '"collected"'), encoding="utf-8")
    assert G.build_guidance(load_graph(cases_dir=cases), _finding("auto_renewal_trap"))["related_case_ids"] == []


def _copy_kg(tmp_path: Path) -> Path:
    kg = tmp_path / "v1"
    shutil.copytree(KG_DIR, kg)
    return kg


def test_loader_fails_fast_on_dangling_edges_and_unknown_template_refs(tmp_path: Path) -> None:
    kg = _copy_kg(tmp_path)
    edges = yaml.safe_load((kg / "edges.yaml").read_text(encoding="utf-8"))
    edges["edges"].append({"from": "auto_renewal_trap", "rel": "PART_OF", "to": "NO-SUCH-NODE"})
    (kg / "edges.yaml").write_text(yaml.safe_dump(edges, allow_unicode=True), encoding="utf-8")
    with pytest.raises(KGError, match="dangling"):
        load_graph(kg_dir=kg)
    kg2 = _copy_kg(tmp_path / "b")
    ct = (kg2 / "clause_types.yaml").read_text(encoding="utf-8").replace("[ECOM-2020-R4-9]", "[ECOM-NOPE]", 1)
    (kg2 / "clause_types.yaml").write_text(ct, encoding="utf-8")
    with pytest.raises(KGError, match="unknown node"):
        load_graph(kg_dir=kg2)


def _sheet(tmp_path: Path, decisions: dict[str, tuple[str, str]]) -> Path:
    with (ROOT / "docs" / "v2" / "KG_REVIEW.csv").open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        if r["item_id"] in decisions:
            r["approve"], r["reviewer_note"] = decisions[r["item_id"]]
    path = tmp_path / "sheet.csv"
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return path


def test_review_sheet_covers_every_quoted_item() -> None:
    with (ROOT / "docs" / "v2" / "KG_REVIEW.csv").open(encoding="utf-8-sig", newline="") as fh:
        ids = {r["item_id"] for r in csv.DictReader(fh)}
    assert {i for i, _ in _quoted_items()} <= ids


def test_apply_kg_review_dry_run_then_apply(tmp_path: Path) -> None:
    kg = _copy_kg(tmp_path)
    sheet = _sheet(tmp_path, {
        "CPA-2019-S2-47": ("yes", ""),
        "CPA-2019-S100": ("no", "test rejection"),
        "subscription_trap|RELATED_TO|auto_renewal_trap": ("yes", ""),
    })
    before = {p.name: p.read_text(encoding="utf-8") for p in kg.glob("*.yaml")}
    assert apply_kg_review.run(sheet, kg, "N. Rahul", apply=False) == 0
    assert {p.name: p.read_text(encoding="utf-8") for p in kg.glob("*.yaml")} == before
    assert apply_kg_review.run(sheet, kg, "N. Rahul", apply=True) == 0
    graph = load_graph(kg_dir=kg)
    assert graph.nodes["CPA-2019-S2-47"]["provenance"]["verified"] == "checked_by_team"
    assert "CPA-2019-S100" not in graph.nodes  # rejected nodes are dropped, with their edges
    g = G.build_guidance(graph, _finding("forced_arbitration"))
    assert "CPA-2019-S100" not in {law["statute_id"] for law in g["laws"]}
    law = next(x for x in G.build_guidance(graph, _finding("auto_renewal_trap"))["laws"] if x["statute_id"] == "CPA-2019-S2-47")
    assert law["verified"] == "checked_by_team"


def test_apply_kg_review_refuses_bad_values(tmp_path: Path) -> None:
    kg = _copy_kg(tmp_path)
    sheet = _sheet(tmp_path, {"CPA-2019-S2-47": ("maybe", "")})
    assert apply_kg_review.run(sheet, kg, "N. Rahul", apply=True) == 1
