# ruff: noqa: E501
"""CC-5: citation checker (backend/app/v2/citations.py) - good, bad and tricky answers."""

from __future__ import annotations

import pytest

from backend.app.kg.load import get_graph
from backend.app.v2 import citations as C
from backend.app.v2.case_index import load_case_library

CLAUSE = ("Annual memberships renew automatically for another year at the then-current price unless you cancel "
          "before the renewal date. The annual membership fee is Rs. 18,000.")
PHARMEASY = "ccpa-2025-axelia-pharmeasy"


@pytest.fixture(scope="module")
def kg():  # noqa: ANN201
    return get_graph()


@pytest.fixture(scope="module")
def lib() -> dict:
    return load_case_library()


@pytest.fixture(scope="module")
def known(kg, lib) -> C.AllowList:
    return C.known_list(kg, lib)


@pytest.fixture(scope="module")
def allow(kg, lib) -> C.AllowList:
    return C.allow_list(kg, ["CPA-2019-S2-47", "ECOM-2020-R4-9", "district-commission", "DL-COMPLAINT-2Y"],
                        [{"clause_id": "c003", "text": CLAUSE}], lib, [PHARMEASY])


def run(text: str, allow: C.AllowList, known: C.AllowList) -> C.CheckResult:
    return C.check(text, allow, known)


def kinds(r: C.CheckResult) -> list[str]:
    return [f.kind for f in r.failures]


# --------------------------------------------------------------------------- good
GOOD = ('Your clause [[clause:c003]] says "Annual memberships renew automatically for another year" and the fee is '
        "Rs. 18,000. Under Section 2(47) of the Consumer Protection Act, 2019 [[provision:CPA-2019-S2-47]] this may be "
        "an unfair trade practice. Rule 4(9) of the E-Commerce Rules 2020 [[provision:ECOM-2020-R4-9]] requires "
        "consent by an explicit action. You can complain to the District Commission [[forum:district-commission]] "
        "within two years. In the matter of Axelia Solutions Pvt. Ltd. [[case:" + PHARMEASY + "]] the CCPA ordered "
        "the company to stop the auto subscription feature.")


def test_good_answer_passes(allow, known) -> None:
    r = run(GOOD, allow, known)
    assert r.ok, r.failures
    got = {(c["kind"], c["ref_id"]) for c in r.citations}
    assert got == {("clause", "c003"), ("statute", "CPA-2019-S2-47"), ("statute", "ECOM-2020-R4-9"),
                   ("forum", "district-commission"), ("case", PHARMEASY)}
    assert all(c["source_url"] for c in r.citations if c["kind"] != "clause")
    assert "[[" not in r.rendered and "Section 2(47) of the Consumer Protection Act, 2019 this" in r.rendered
    assert C.failure_counts(r) == {}


def test_statute_marker_allowed_through_its_provision(allow, known) -> None:
    assert run("This is covered by the Consumer Protection Act, 2019 [[statute:CPA-2019]].", allow, known).ok


def test_plain_text_without_legal_references_passes(allow, known) -> None:
    r = run("Write to the business and keep a copy of your message. Check your bank statement every month.", allow, known)
    assert r.ok and r.citations == []


# --------------------------------------------------------------------------- markers
@pytest.mark.parametrize(("marker", "kind", "detail"), [
    ("[[provision:CPA-2019-S69-1]]", "marker_not_allowed", "exists"),   # real KG id, not given for this request
    ("[[case:ccpa-2024-zomato]]", "marker_not_allowed", "exists"),      # real case, not given
    ("[[case:ncdrc-2019-sharma]]", "marker_not_allowed", "unknown"),    # invented id
    ("[[clause:c999]]", "marker_not_allowed", "unknown"),
    ("[[law:CPA-2019]]", "marker_malformed", "unknown marker kind"),
    ("[[ clause c003 ]]", "marker_malformed", "not of the form"),
    ("[[forum:CPA-2019-S2-47]]", "marker_not_allowed", "exists"),       # allowed id, wrong kind
])
def test_bad_markers(allow, known, marker, kind, detail) -> None:
    r = run(f"See {marker} for this.", allow, known)
    assert kinds(r) == [kind] and detail in r.failures[0].detail
    assert "[[" not in r.rendered


# --------------------------------------------------------------------------- free-text references
@pytest.mark.parametrize("text", [
    "Section 2(47) applies here.",
    "Under s. 2(47) this may be unfair.",
    "Sec. 2(47) of the CPA 2019 defines it.",
    "The Consumer Protection Act, 2019 protects you.",
    "The Act protects you and these Rules apply.",              # generic, not a named statute
    "Rule 4(9) of the Consumer Protection (E-Commerce) Rules, 2020 needs explicit consent.",
    "The District Consumer Disputes Redressal Commission hears such complaints.",
    "CCPA v. Axelia Solutions Pvt. Ltd. is about an auto-added membership.",
])
def test_allowed_free_text_references(allow, known, text) -> None:
    r = run(text, allow, known)
    assert r.ok, r.failures


@pytest.mark.parametrize(("text", "kind"), [
    ("Section 2(46) of the Consumer Protection Act, 2019 makes this an unfair contract.", "reference_not_allowed"),  # exists, not allowed
    ("Section 69 gives you two years.", "reference_not_allowed"),
    ("Section 2(47) of the E-Commerce Rules 2020 applies.", "reference_unknown"),       # right number, wrong statute
    ("Section 2(47)(a) is the relevant part.", "reference_unknown"),                     # more specific than allowed
    ("Article 21 of the Constitution protects you.", "reference_unknown"),
    ("The Information Technology Act, 2000 also applies.", "reference_unknown"),
    ("The Consumer Protection Act, 1986 applies.", "reference_unknown"),                # right name, wrong year
    ("The Consumer Protection Rules forbid this.", "reference_unknown"),                # invented statute name
    ("In Sharma v. Union of India the court struck down such a clause.", "reference_unknown"),
    ("See Indian Medical Association vs V.P. Shantha.", "reference_unknown"),
    ("This was held in (2019) 5 SCC 123.", "reference_unknown"),
    ("See AIR 2020 SC 456.", "reference_unknown"),
    ("In the matter of Zepto Marketplace Private Ltd the CCPA acted.", "reference_not_allowed"),  # real case, not allowed
    ("You can also go to the National Commission.", "reference_not_allowed"),
    ("The Supreme Court has held this unfair.", "reference_unknown"),
    ("Complain to the Banking Ombudsman.", "reference_unknown"),
])
def test_unsupported_free_text_references(allow, known, text, kind) -> None:
    r = run(text, allow, known)
    assert kind in kinds(r), (text, r.failures)


def test_parent_section_of_an_allowed_sub_clause(kg, known) -> None:
    allow = C.allow_list(kg, ["CPA-2019-S2-46-vi"])
    assert C.check("Section 2(46) of the Consumer Protection Act, 2019 lists unfair contracts.", allow, known).ok
    assert not C.check("Section 2(46)(ii) of the Consumer Protection Act, 2019 also applies.", allow, known).ok


def test_document_clause_number(allow, known) -> None:
    assert run("Clause 3 of your document renews automatically.", allow, known).ok
    assert not run("Clause 7 of your document is unfair.", allow, known).ok


# --------------------------------------------------------------------------- quotes
@pytest.mark.parametrize("text", [
    'The clause says "renew automatically for another year at the then-current price".',
    "The clause says “renew   automatically for another\nyear at the then-current price”.",   # whitespace + curly quotes
    'It says "Annual memberships renew automatically ... unless you cancel before the renewal date".',  # ellipsis
    'The Act defines it as "a trade practice which, for the purpose of promoting the sale".',             # provision quote across a line break
    'The order said "discontinue with immediate effect the auto subscription feature".',                 # case text.txt
    'This is called an "unfair trade practice".',                                                       # short term: not a quotation
])
def test_verbatim_quotes_pass(allow, known, text) -> None:
    r = run(text, allow, known)
    assert r.ok, r.failures


@pytest.mark.parametrize("text", [
    'The clause says "renew automatically for another two years at the then-current price".',   # altered
    'The clause says "renew automatically for another year at a fixed price".',                  # altered ending
    'It says "unless you cancel before the renewal date ... Annual memberships renew automatically".',  # pieces out of order
    'The Act says "every unfair contract term is void and unenforceable".',                     # invented law text
    'The order said "the company shall refund every consumer twice the amount".',               # invented case quote
])
def test_altered_or_invented_quotes_fail(allow, known, text) -> None:
    assert kinds(run(text, allow, known)) == ["quote_not_found"]


# --------------------------------------------------------------------------- numbers
@pytest.mark.parametrize("text", [
    "The fee is Rs. 18,000 a year.",
    "The fee is ₹18,000.",
    "You must complain within two years.",
    "You must complain within 2 years.",
    f"PharmEasy was told to pay ₹2,00,000 [[case:{PHARMEASY}]].",   # cited case text (OCR) reads "= 2, 00,000"
])
def test_supported_numbers(allow, known, text) -> None:
    r = run(text, allow, known)
    assert r.ok, r.failures


@pytest.mark.parametrize("text", [
    "The fee is ₹20,000.",
    "You must complain within 30 days.",
    "You must complain within three years.",
    "The penalty can be up to Rs. 10 lakh.",
    "Claims up to one crore rupees go to the District Commission.",     # invented limit
])
def test_invented_numbers_fail(allow, known, text) -> None:
    assert "number_not_supported" in kinds(run(text, allow, known))


def test_case_numbers_need_the_case_cited(allow, known) -> None:
    assert "number_not_supported" in kinds(run("PharmEasy was told to pay ₹2,00,000.", allow, known))


def test_numbers_supported_once_the_source_is_allowed(kg, known) -> None:
    allow = C.allow_list(kg, ["JR-2021-R3", "district-commission"])
    assert C.check("Claims up to fifty lakh rupees go to the District Commission.", allow, known).ok
    assert C.check("Claims up to ₹50 lakh go to the District Commission.", allow, known).ok


# --------------------------------------------------------------------------- on failure
def test_drop_failing_sentences_and_counts(allow, known) -> None:
    text = ("The fee is Rs. 18,000. In Sharma v. Union of India the court agreed. "
            "You must complain within 30 days. Section 2(47) applies.")
    r = run(text, allow, known)
    assert C.failure_counts(r) == {"reference_unknown": 1, "number_not_supported": 1}
    kept = C.drop_failing_sentences(text, r)
    assert kept == "The fee is Rs. 18,000. Section 2(47) applies."
    assert run(kept, allow, known).ok


def test_sentence_spans_keep_abbreviations() -> None:
    text = "See s. 2(47) and Rs. 750 here. Next one."
    assert [text[s:e].strip() for s, e in C.sentence_spans(text)] == ["See s. 2(47) and Rs. 750 here.", "Next one."]


def test_empty_allow_list_rejects_every_reference(known) -> None:
    r = C.check("Under Section 2(47) of the Consumer Protection Act, 2019 [[provision:CPA-2019-S2-47]] you "
                "may complain to the District Commission.", C.AllowList(), known)
    assert set(kinds(r)) == {"marker_not_allowed", "reference_not_allowed"}
