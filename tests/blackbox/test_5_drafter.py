"""Drafter: asks for missing facts, invents nothing, cites law, returns a Word file."""

from __future__ import annotations

import html
import io
import json
import re
import zipfile

import pytest
from helpers import check, finding_for, post, request

READY = ["grievance_officer_complaint", "legal_notice", "consumer_complaint"]
DETAILS = {
    "user_name": "Meera Testwala",
    "user_address": "14 Example Lane, Sampletown 600001",
    "user_email": "meera.testwala@example.test",
    "user_phone": "9000000000",
    "other_party": "ExampleCo Private Limited",
    "other_party_address": "2 Placeholder Road, Sampletown 600002",
    "dates": "Subscribed on 3 March 2026; charged again on 3 March 2027",
    "amount_inr": 4321,
    "facts": "My card was charged again without any reminder and the company refused to refund it.",
    "order_or_account_id": "EX-ORDER-7788",
    "purchase_date": "3 March 2026",
    "problem_date": "3 March 2027",
    "place": "Sampletown",
    "reply_within_days": 15,
    "letter_date": "10 March 2027",
    "documents": ["Card statement showing the charge", "Email refusing the refund"],
}


def body(draft_type: str, **extra) -> dict:
    out = {
        "draft_type": draft_type,
        "finding": finding_for("auto_renewal"),
        "claim_value_inr": 4321,
        "remedy_wanted": ["refund"],
    }
    out.update(extra)
    return out


def draft(draft_type: str, **extra) -> dict:
    data = post("/api/v2/draft", body(draft_type, **extra))
    check("DraftResponse", data)
    return data


def full(draft_type: str, **extra) -> dict:
    data = draft(draft_type, details=DETAILS, **extra)
    assert data["metadata"]["status"] == "ready", data.get("missing_fields")
    return data


def docx_text(payload: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    xml = re.sub(r"</w:p>", "\n", xml)
    return html.unescape(re.sub(r"<[^>]+>", "", xml))


@pytest.mark.parametrize("draft_type", READY)
def test_missing_facts_become_questions_not_text(draft_type: str) -> None:
    data = draft(draft_type)
    assert data["metadata"]["status"] == "needs_details"
    assert data.get("sections") == [] and data["body_markdown"] == ""
    assert data["missing_fields"]
    for item in data["missing_fields"]:
        check("MissingField", item)
        assert item["question"].strip()


@pytest.mark.parametrize("draft_type", READY)
def test_only_the_absent_fact_is_asked_for(draft_type: str) -> None:
    details = {k: v for k, v in DETAILS.items() if k != "user_name"}
    data = draft(draft_type, details=details)
    assert [m["field"] for m in data.get("missing_fields", [])] == ["user_name"], data.get(
        "missing_fields"
    )
    assert data["body_markdown"] == ""


@pytest.mark.parametrize("draft_type", READY)
def test_blanks_only_when_asked(draft_type: str) -> None:
    data = draft(draft_type, allow_blanks=True)
    assert data["body_markdown"] and data["placeholders"]
    assert re.search(r"\[[A-Z][A-Z0-9 _/'’,.()-]{2,}\]", data["body_markdown"]), data[
        "body_markdown"
    ][:800]


@pytest.mark.parametrize("draft_type", READY)
def test_full_draft_uses_my_facts_and_cites_law(draft_type: str) -> None:
    data = full(draft_type)
    text = data["body_markdown"]
    assert DETAILS["user_name"] in text and DETAILS["other_party"] in text
    assert data["citations"]
    ids = {c["statute_id"] for c in data["citations"]}
    # sections may also cite a forum node, which is not a law and so has no LawRef
    ids |= {"district-commission", "state-commission", "national-commission"}
    ids |= {"platform-grievance-officer", "ccpa-complaint"}
    for cit in data["citations"]:
        assert cit["source_url"].startswith("http"), cit
    for section in data["sections"]:
        unknown = [i for i in section["citation_ids"] if i not in ids]
        assert not unknown, (section["heading"], unknown)
    assert "not legal advice" in (data["disclaimer"] + text).lower()


@pytest.mark.parametrize("draft_type", READY)
def test_nothing_is_invented(draft_type: str) -> None:
    text = full(draft_type)["body_markdown"]
    given = json.dumps(DETAILS)
    for email in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+[\w]", text):
        assert email in given, f"invented email {email}"
    for phone in re.findall(r"(?<![\w-])[6-9]\d{9}(?![\w-])", text):
        assert phone in given, f"invented phone {phone}"
    months = "January|February|March|April|May|June|July|August|September|October|November|December"
    quoted = " ".join(re.findall(r"[\"“]([^\"”]+)[\"”]", text))
    for date in re.findall(rf"\b\d{{1,2}} (?:{months}),? \d{{4}}\b", text):
        assert date in given or date in quoted, f"date not supplied by me: {date}"
    # "₹50 lakh" / "₹2 crore" are the legal value limits, not facts about the user
    for amount in re.findall(r"(?:₹|Rs\.?|INR)\s?([\d,]*\d)(?![\d,]|\s?(?:lakh|crore))", text):
        value = amount.replace(",", "")
        assert value == "4321" or amount in quoted or "5000" == value, f"amount {amount}"


@pytest.mark.parametrize("draft_type", READY)
def test_same_input_same_draft(draft_type: str) -> None:
    assert full(draft_type)["body_markdown"] == full(draft_type)["body_markdown"]


@pytest.mark.parametrize(
    ("draft_type", "expected"),
    [
        (
            "consumer_complaint",
            [
                "BEFORE THE",
                "Versus",
                "Section 35(1)(a)",
                "most respectfully prayed",
                "Annexure",
                "verify",
            ],
        ),
        ("legal_notice", ["LEGAL NOTICE", "Registered Post", "Without prejudice"]),
        ("grievance_officer_complaint", ["Grievance Officer", "forty-eight hours", "one month", "Without prejudice"]),
    ],
)
def test_documented_structure(draft_type: str, expected: list[str]) -> None:
    text = full(draft_type)["body_markdown"].lower()
    missing = [e for e in expected if e.lower() not in text]
    assert not missing, (missing, text[:900])


@pytest.mark.parametrize(
    ("value", "level"), [(4321, "District"), (10_000_000, "State"), (50_000_000, "National")]
)
def test_complaint_goes_to_the_commission_for_its_value(value: int, level: str) -> None:
    text = full("consumer_complaint", claim_value_inr=value)["body_markdown"]
    head = re.search(r"BEFORE THE\s+(.{0,120})", text, re.I)
    assert head and level.lower() in head.group(1).lower(), head and head.group(0)


def test_data_selling_draft_says_dpdp_law_is_not_collected() -> None:
    data = full("legal_notice", finding=finding_for("data"))
    text = json.dumps([data.get("body_markdown"), data.get("warnings")])
    assert re.search(r"not (yet )?(been )?(collected|held|in our)|(do|does) not (yet )?hold", text), (
        data.get("warnings"),
        [c["statute_id"] for c in data["citations"]],
    )


def test_signed_draft_warns_instead_of_claiming_no_waiver() -> None:
    data = full("legal_notice", signed=True)
    assert not re.search(r"(does|do|shall) not (amount to a )?waive", data["body_markdown"], re.I)
    assert data.get("warnings") and re.search(r"sign|waiv", " ".join(data["warnings"]), re.I), (
        data.get("warnings")
    )


@pytest.mark.parametrize("draft_type", READY)
def test_word_file(draft_type: str) -> None:
    status, headers, payload = request(
        "POST", "/api/v2/draft/docx", body(draft_type, details=DETAILS)
    )
    assert status == 200, payload[:400]
    assert headers["content-type"].startswith(
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    assert f"{draft_type}.docx" in headers.get("content-disposition", "")
    text = docx_text(payload)
    for fact in (DETAILS["user_name"], DETAILS["other_party"]):
        assert fact in text
    assert "[[" not in text


@pytest.mark.parametrize("draft_type", READY)
def test_word_file_refuses_when_facts_are_missing(draft_type: str) -> None:
    status, _, payload = request("POST", "/api/v2/draft/docx", body(draft_type))
    assert status == 422, (status, payload[:200])
    data = json.loads(payload)
    assert data["message"].strip() and data["missing_fields"], data


@pytest.mark.parametrize("draft_type", ["negotiation_email", "fair_clause"])
def test_stub_types_say_they_are_stubs(draft_type: str) -> None:
    data = draft(draft_type, details=DETAILS)
    assert data.get("stub") is True, data.get("metadata")
