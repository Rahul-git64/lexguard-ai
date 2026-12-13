"""Nothing personal comes back in error messages. All markers are made up."""

from __future__ import annotations

import pytest
from helpers import constructed_finding, request

NAME = "Zyxandra Quillfeather"
EMAIL = "zyxandra.marker@example.test"
PHONE = "9000012345"
ID_NO = "234567890123"
PII = f"{NAME} {EMAIL} {PHONE} {ID_NO}"
MARKERS = [NAME, "Zyxandra", EMAIL, PHONE, ID_NO]
F = constructed_finding("auto_renewal_trap", PII)

CASES = {
    "analyze-not-a-contract": ("/api/v2/analyze", {"text": f"Happy birthday {PII}! " * 8}),
    "analyze-wrong-type": ("/api/v2/analyze", {"text": {"note": PII}}),
    "analyze-bad-enum": ("/api/v2/analyze", {"text": "x", "doc_type": PII}),
    "analyze-bad-file": ("/api/v2/analyze", {"file_b64": "!!" + PII, "filename": PII + ".pdf"}),
    "guidance-missing-finding": ("/api/v2/findings/guidance", {"state": PII}),
    "guidance-bad-value": ("/api/v2/findings/guidance", {"finding": F, "claim_value_inr": PII}),
    "cases-bad-top-k": ("/api/v2/cases/search", {"query": PII, "top_k": PII}),
    "chat-missing-document": ("/api/v2/chat", {"messages": [{"role": "user", "content": PII}]}),
    "chat-bad-role": (
        "/api/v2/chat",
        {"messages": [{"role": PII, "content": PII}], "document": {"clauses": []}},
    ),
    "stream-missing-document": (
        "/api/v2/chat/stream",
        {"messages": [{"role": "user", "content": PII}]},
    ),
    "draft-missing-finding": (
        "/api/v2/draft",
        {"draft_type": "legal_notice", "details": {"user_name": NAME, "facts": PII}},
    ),
    "draft-bad-amount": (
        "/api/v2/draft",
        {"draft_type": "legal_notice", "finding": F, "details": {"amount_inr": PII}},
    ),
    "docx-missing-facts": (
        "/api/v2/draft/docx",
        {"draft_type": "legal_notice", "finding": F, "details": {"facts": PII}},
    ),
}


def _assert_clean(status: int, payload: bytes) -> None:
    assert status < 500, (status, payload[:300])
    if status >= 400:
        text = payload.decode("utf-8", "replace")
        leaked = [m for m in MARKERS if m in text]
        assert not leaked, f"{status} echoes {leaked}: {text[:500]}"


@pytest.mark.parametrize(("path", "payload"), CASES.values(), ids=CASES)
def test_error_body_has_no_personal_data(path: str, payload: dict) -> None:
    status, _, res = request("POST", path, payload)
    assert status >= 400, f"expected an error, got {status}"
    _assert_clean(status, res)


@pytest.mark.parametrize("path", ["/api/v2/analyze", "/api/v2/draft", "/api/v2/chat"])
def test_malformed_json_has_no_personal_data(path: str) -> None:
    status, _, res = request("POST", path, raw=f'{{"text": "{PII}" '.encode())
    assert status >= 400
    _assert_clean(status, res)


def test_unknown_case_id_is_not_echoed() -> None:
    status, _, res = request("GET", f"/api/v2/cases/{EMAIL}")
    assert status == 404
    _assert_clean(status, res)
