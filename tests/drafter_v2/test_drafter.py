# ruff: noqa: E501
"""CC-7 drafter: golden drafts, missing fields, grounding, determinism, contract shape, privacy, .docx."""

from __future__ import annotations

import builtins
import copy
import io
import json
import logging
import re
from pathlib import Path

import pytest

from backend.app.kg import guidance as G
from backend.app.kg.load import load_graph
from backend.app.v2 import drafter as D
from tests.api_v2.conftest import validate
from tests.drafter_v2.fixtures import DATA_FINDING, DETAILS, FINDING, PERSONAL, TYPES, UNFAIR_FINDING, request

ROOT = Path(__file__).resolve().parent.parent.parent
GOLDEN = Path(__file__).resolve().parent / "golden"
KG = load_graph()
SPECS = D.load_specs()


def draft(t: str, **extra) -> dict:
    return D.build_draft(KG, request(t, **extra))


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


# --------------------------------------------------------------------------- golden + structure
@pytest.mark.parametrize("t", TYPES)
def test_full_input_matches_golden(t: str) -> None:
    d = draft(t)
    assert d["body_markdown"] == (GOLDEN / f"{t}.md").read_text(encoding="utf-8")
    assert d["stub"] is False and d["missing_fields"] == [] and d["placeholders"] == []
    assert d["metadata"]["sentences_dropped"] == 0
    assert [s["heading"] for s in d["sections"]] == [s["heading"] for s in SPECS[t]["sections"]]
    assert d["disclaimer"] == "Not legal advice — review before sending."


DEBIT = {**FINDING, "quote": "No reminder will be sent before a debit, and the mandate can only be cancelled by visiting a branch."}


@pytest.mark.parametrize("t", TYPES)
def test_rbi_rights_are_one_sentence_not_grounds(t: str) -> None:  # CC-13 follow-up
    d = draft(t, finding=DEBIT)
    body = _flat(d["body_markdown"])
    assert body.count("E-mandate Framework, 2026") == 1 and "Paragraph" not in body
    assert "entitled to a pre-debit notification at least 24 hours before" in body and "misstates the customer's rights" in body
    assert "Section 2(47)" in body and d["metadata"]["sentences_dropped"] == 0
    assert {"RBI-EMANDATE-2026-P6-a", "RBI-EMANDATE-2026-P4-b"} <= {x["statute_id"] for x in d["citations"]}


@pytest.mark.parametrize("quote", [FINDING["quote"], "Dues are collected by e-NACH mandate and no reminder will be sent."])
def test_rbi_sentence_is_left_out_when_it_would_not_be_true(quote: str) -> None:
    d = draft("consumer_complaint", finding={**FINDING, "quote": quote})
    assert "E-mandate" not in d["body_markdown"]


@pytest.mark.parametrize("t", TYPES)
def test_same_input_same_output(t: str) -> None:
    a, b = draft(t), D.build_draft(load_graph(), copy.deepcopy(request(t)))
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


@pytest.mark.parametrize("t", TYPES)
def test_response_matches_the_contract_shape(t: str) -> None:
    validate(draft(t), {"$ref": "#/components/schemas/DraftResponse"})
    validate(D.build_draft(KG, {"draft_type": t, "finding": FINDING, "details": {}}), {"$ref": "#/components/schemas/DraftResponse"})


# --------------------------------------------------------------------------- missing fields / blanks
@pytest.mark.parametrize("t", TYPES)
def test_missing_fields_are_questions_not_inventions(t: str) -> None:
    d = D.build_draft(KG, {"draft_type": t, "finding": FINDING, "details": {}})
    required = [f["id"] for f in SPECS[t]["fields"]["required"]]
    assert [m["field"] for m in d["missing_fields"]] == required
    assert all("?" in m["question"] for m in d["missing_fields"])
    assert d["body_markdown"] == "" and d["sections"] == [] and d["metadata"]["status"] == "needs_details"


@pytest.mark.parametrize("t", TYPES)
def test_allow_blanks_uses_visible_placeholders(t: str) -> None:
    d = D.build_draft(KG, {"draft_type": t, "finding": FINDING, "details": {}, "allow_blanks": True})
    assert d["placeholders"] and d["missing_fields"]
    for ph in d["placeholders"]:
        assert re.fullmatch(r"\[[A-Z ]+\]", ph)
    assert "[YOUR NAME]" in d["body_markdown"]
    # nothing a user did not give appears: no sample values, no dates, no rupee amounts other than law bands
    for p in PERSONAL:
        assert p not in d["body_markdown"]
    assert not re.search(r"Date: \d", d["body_markdown"])


def test_one_of_contact_is_enough() -> None:
    details = {k: v for k, v in DETAILS.items() if k != "user_email"}
    d = D.build_draft(KG, request("grievance_officer_complaint", details=details))
    assert d["missing_fields"] == [] and "Phone: +91 00000 00000" in d["body_markdown"]


# --------------------------------------------------------------------------- grounding
@pytest.mark.parametrize("t", TYPES)
def test_no_citation_outside_the_knowledge_graph(t: str) -> None:
    d = draft(t)
    allowed_quotes = [_flat(n["provenance"]["quote"]) for n in KG.nodes.values() if n.get("provenance")]
    allowed_quotes += [_flat(FINDING["quote"])]
    for s, spec in zip(d["sections"], [x for x in SPECS[t]["sections"]], strict=False):
        for cid in s["citation_ids"]:
            assert cid in KG.nodes, cid
            assert KG.nodes[cid]["type"] in spec["may_cite"], (s["heading"], cid)
    for law in d["citations"]:
        node = KG.nodes[law["statute_id"]]
        assert node["type"] == "Provision" and law["verified"] == node["provenance"]["verified"]
        assert law["source_url"] == node["provenance"]["source_url"]
    for q in re.findall(r"“([^”]+)”", d["body_markdown"]):
        q = _flat(q)
        assert any(q in a for a in allowed_quotes) or any(q in a.lstrip("(abcdefg) ") for a in allowed_quotes), q[:80]
    assert set(d["metadata"]["pending_check"]) <= set(KG.nodes)


def test_every_legal_sentence_survives_the_citation_checker() -> None:
    for t in TYPES:
        assert draft(t)["metadata"]["sentences_dropped"] == 0


def test_a_failing_sentence_is_dropped_and_counted(monkeypatch) -> None:
    orig = D.BUILDERS["rights"]
    monkeypatch.setitem(D.BUILDERS, "rights", lambda c: orig(c) + " See Section 420 of the Indian Penal Code, 1860.")
    d = draft("legal_notice")
    rights = next(s for s in d["sections"] if s["heading"] == "Without prejudice")
    assert "420" not in rights["body"] and "without prejudice to my other rights and remedies." in rights["body"]
    assert d["metadata"]["sentences_dropped"] >= 1
    assert any("could not be checked" in w for w in d["warnings"])


def test_section_may_not_cite_outside_its_spec(monkeypatch) -> None:
    orig = D.BUILDERS["rights"]
    monkeypatch.setitem(D.BUILDERS, "rights", lambda c: orig(c) + " [[provision:CPA-2019-S69-1]]")
    with pytest.raises(D.DrafterSpecError):
        draft("legal_notice")


def test_data_selling_has_no_law_and_says_so() -> None:
    for t in TYPES:
        d = D.build_draft(KG, request(t, finding=DATA_FINDING))
        assert "We have not collected the law text" in d["body_markdown"]
        assert any("data_selling" in w for w in d["warnings"])
        assert not any(c["statute_id"].startswith(("DPDP", "IT-")) for c in d["citations"])


def test_signed_adds_no_unsupported_waiver_paragraph() -> None:
    d = draft("legal_notice", signed=True)
    assert any("KG_GAPS G12" in w for w in d["warnings"])
    assert "waive" not in next(s for s in d["sections"] if s["heading"] == "Without prejudice")["body"].lower()


# --------------------------------------------------------------------------- Commission level (shared function)
def test_commission_comes_from_the_shared_select_forums(monkeypatch) -> None:
    calls = []
    real = G.select_forums

    def spy(*a, **k):
        calls.append(a[2] if len(a) > 2 else k.get("claim_value_inr"))
        return real(*a, **k)

    monkeypatch.setattr(G, "select_forums", spy)
    draft("consumer_complaint")
    assert 999 in calls


@pytest.mark.parametrize(("value", "finding", "forum"), [
    (999, FINDING, "District Consumer Disputes Redressal Commission"),
    (3_00_00_000, FINDING, "National Consumer Disputes Redressal Commission"),
    (30_00_000, UNFAIR_FINDING, "State Consumer Disputes Redressal Commission"),  # unfair contracts: State up to ten crore
])
def test_complaint_heading_uses_the_right_commission(value: float, finding: dict, forum: str) -> None:
    d = D.build_draft(KG, request("consumer_complaint", claim_value_inr=value, finding=finding))
    assert d["sections"][0]["body"].startswith(f"BEFORE THE {forum.upper()}")


# --------------------------------------------------------------------------- privacy
def test_personal_fields_never_reach_logs_or_warnings(caplog) -> None:
    caplog.set_level(logging.DEBUG)
    for t in TYPES:
        d = D.build_draft(KG, request(t, finding=dict(FINDING, quote="Section 420 of the Indian Penal Code applies to SAMPLE USER.")))
        for w in d["warnings"]:
            assert not any(p in w for p in PERSONAL), w
    assert not any(p in caplog.text for p in PERSONAL)


def test_validation_errors_do_not_echo_personal_values(client) -> None:
    body = request("legal_notice")
    body["details"]["reply_within_days"] = "SAMPLE USER secret"
    r = client.post("/api/v2/draft", json=body)
    assert r.status_code == 422 and "SAMPLE USER" not in r.text and "secret" not in r.text


# --------------------------------------------------------------------------- API, stubs, .docx
def test_api_draft_and_config(client, check) -> None:
    r = client.post("/api/v2/draft", json=request("legal_notice"))
    check("/api/v2/draft", "post", r)
    assert r.json()["stub"] is False and r.json()["sections"]
    status = client.get("/api/v2/config").json()["draft_type_status"]
    assert status == {"grievance_officer_complaint": "ready", "legal_notice": "ready", "consumer_complaint": "ready",
                      "negotiation_email": "stub", "fair_clause": "stub"}
    g = client.post("/api/v2/draft", json=request("grievance_officer_complaint"))
    assert g.status_code == 200 and g.json()["title"] == "Complaint to the grievance officer"


@pytest.mark.parametrize("t", ["negotiation_email", "fair_clause"])
def test_stub_types_are_marked(client, t: str) -> None:
    r = client.post("/api/v2/draft", json={"draft_type": t, "finding": FINDING})
    assert r.status_code == 200 and r.json()["stub"] is True and r.json()["metadata"]["status"] == "stub"


def test_docx_export(client) -> None:
    from docx import Document

    r = client.post("/api/v2/draft/docx", json=request("consumer_complaint"))
    assert r.status_code == 200 and r.headers["content-type"].startswith(D.__dict__.get("DOCX", "application/vnd.openxmlformats"))
    assert "SAMPLE" not in r.headers.get("content-disposition", "")
    doc = Document(io.BytesIO(r.content))
    headings = [p.text for p in doc.paragraphs if p.style.name.startswith("Heading")]
    hidden = {s["heading"] for s in SPECS["consumer_complaint"]["sections"] if not s.get("show_heading", True)}
    expected = [s["heading"] for s in draft("consumer_complaint")["sections"] if s["heading"] not in hidden]
    assert headings[: len(expected)] == expected and "Law cited" in headings
    assert doc.paragraphs[-1].text == D.DISCLAIMER


def test_docx_missing_details_is_422(client) -> None:
    r = client.post("/api/v2/draft/docx", json={"draft_type": "legal_notice", "finding": FINDING, "details": {}})
    assert r.status_code == 422 and r.json()["missing_fields"]


def test_docx_without_python_docx_is_501(client, monkeypatch) -> None:
    real_import = builtins.__import__

    def fake_import(name, *a, **k):
        if name == "docx" or name.startswith("docx."):
            raise ImportError("no docx")
        return real_import(name, *a, **k)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    r = client.post("/api/v2/draft/docx", json=request("legal_notice"))
    assert r.status_code == 501 and "python-docx" in r.json()["message"]


# --------------------------------------------------------------------------- CC-11 standard anatomy
def _sec(d: dict, heading: str) -> str:
    return next(s["body"] for s in d["sections"] if s["heading"] == heading)


def test_complaint_has_the_standard_parts_in_order() -> None:
    body = draft("consumer_complaint")["body_markdown"]
    marks = ["BEFORE THE DISTRICT", "Consumer Complaint No. ________ of 20____", "… Complainant", "Versus",
             "… Opposite Party", "Complaint under Section 35(1)(a)", "## Facts", "## Grounds", "## Jurisdiction",
             "## Limitation", "## Prayer", "most respectfully prayed", "\n(a) ", "\n(b) ", "Annexure A-1:", "Annexure A-2:",
             "## Verification", "do hereby verify", "Verified at Sample District on"]
    positions = [body.index(m) for m in marks]
    assert positions == sorted(positions)
    assert not body.startswith("#"), "a complaint starts with the court heading, not a title"


def test_section_35_is_cited_and_checked_like_any_other_law() -> None:
    d = draft("consumer_complaint")
    s = next(x for x in d["sections"] if x["heading"] == "Complaint under")
    assert s["citation_ids"] == ["CPA-2019-S35-1-a"]


@pytest.mark.parametrize("t", TYPES)
def test_paragraphs_are_numbered_without_gaps_and_verification_matches(t: str) -> None:
    d = draft(t)
    nums = [int(n) for s in d["sections"] for n in re.findall(r"(?m)^(\d+)\. (?=[A-Z])", s["body"])]
    nums = [n for n in nums if n != 69]  # the quoted text of s.69 begins "69. (1)" inside a quotation
    assert nums == list(range(1, len(nums) + 1))
    assert "{LAST_PARA}" not in d["body_markdown"]
    if t == "consumer_complaint":
        assert f"paragraphs 1 to {nums[-1]} are true" in d["body_markdown"]


def test_fixed_formula_wording_states_no_law() -> None:
    from backend.app.v2 import citations as C

    d = draft("consumer_complaint")
    for heading in ("Signature", "Verification"):
        assert not C.find_references(_sec(d, heading)), heading
    assert d["metadata"]["sentences_dropped"] == 0


def test_legal_notice_opening_and_closing() -> None:
    body = draft("legal_notice")["body_markdown"]
    assert body.startswith("# LEGAL NOTICE")
    for part in ("By Registered Post / Email", "Sir/Madam,", "I, the undersigned, SAMPLE USER", "I therefore call upon you to:",
                 "without prejudice to my other rights", "Copy retained by the sender."):
        assert part in body


@pytest.mark.parametrize("t", TYPES)
def test_word_export_aligns_the_formal_blocks(t: str) -> None:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document(io.BytesIO(D.to_docx(draft(t))))
    paras = {p.text: p.alignment for p in doc.paragraphs}
    assert paras["Signature: ________"] == WD_ALIGN_PARAGRAPH.RIGHT
    if t == "consumer_complaint":
        assert paras["Versus"] == WD_ALIGN_PARAGRAPH.CENTER
