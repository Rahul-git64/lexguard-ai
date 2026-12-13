"""Black-box helpers: HTTP client, contract validation and self-written inputs."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator, FormatChecker

BASE = os.environ.get("BLACKBOX_BASE", "http://127.0.0.1:8000")
SPEC = yaml.safe_load(
    (Path(__file__).resolve().parents[2] / "api" / "openapi.yaml").read_text("utf-8")
)

CHAT_INTERVAL_S = 3.3  # stays under the documented 20 chat requests per minute
_last_chat = 0.0
chat_modes: set[str] = set()


def request(
    method: str, path: str, body: Any = None, raw: bytes | None = None, timeout: int = 120
) -> tuple[int, dict[str, str], bytes]:
    data = raw if raw is not None else (None if body is None else json.dumps(body).encode())
    req = urllib.request.Request(
        BASE + path, data=data, method=method, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            return res.status, {k.lower(): v for k, v in res.headers.items()}, res.read()
    except urllib.error.HTTPError as err:
        return err.code, {k.lower(): v for k, v in err.headers.items()}, err.read()


def post(path: str, body: Any, expect: int = 200) -> Any:
    status, _, payload = request("POST", path, body)
    assert status == expect, f"POST {path} -> {status}: {payload[:600]!r}"
    return json.loads(payload)


def get(path: str, expect: int = 200) -> Any:
    status, _, payload = request("GET", path)
    assert status == expect, f"GET {path} -> {status}: {payload[:600]!r}"
    return json.loads(payload)


def check(schema_name: str, data: Any) -> None:
    """Validate data against a component schema of api/openapi.yaml."""
    schema = {"$ref": f"#/components/schemas/{schema_name}", "components": SPEC["components"]}
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = [f"{list(e.absolute_path)}: {e.message[:200]}" for e in validator.iter_errors(data)]
    assert not errors, f"{schema_name} contract violations: {errors[:8]}"


def pace_chat() -> None:
    global _last_chat
    wait = CHAT_INTERVAL_S - (time.monotonic() - _last_chat)
    if wait > 0:
        time.sleep(wait)
    _last_chat = time.monotonic()


# --------------------------------------------------------------------------- inputs

HEADER = (
    "TERMS OF SERVICE\n\n"
    "1. This agreement is between ExampleCo Private Limited (the Company) and the user (You) "
    "who subscribes to the streaming Service.\n\n"
)
FOOTER = "\n\n3. You may contact our support team by email with questions about these terms."


def wrap(clause: str) -> str:
    return f"{HEADER}2. {clause}{FOOTER}"


# topic: (unfair clause, accepted clause_type ids, fair look-alike)
PAIRS: dict[str, tuple[str, set[str], str]] = {
    "auto_renewal": (
        "Your subscription renews automatically every year and your card will be charged without "
        "any further notice. To cancel, you must send a signed letter by registered post to our "
        "head office at least 60 days before the renewal date; cancellation requests made online "
        "or by email will not be accepted.",
        {"auto_renewal_trap"},
        "Your subscription renews every year only if you opt in. We will remind you by email and "
        "SMS 7 days before any charge, and you can cancel online in one click at any time before "
        "the renewal date without any fee.",
    ),
    "data": (
        "We may sell, rent or share your personal information, contact list and browsing history "
        "with advertisers, data brokers and other third parties for their own marketing purposes. "
        "You cannot opt out of this.",
        {"data_selling"},
        "We never sell or rent your personal information. We share it only with the payment "
        "processor needed to complete your purchase, and for marketing only if you give separate "
        "consent, which you may withdraw at any time.",
    ),
    "disputes": (
        "All disputes shall be resolved only by binding arbitration before a sole arbitrator "
        "appointed exclusively by the Company. You irrevocably waive your right to approach any "
        "court or consumer commission.",
        {"forced_arbitration", "one_sided_arbitrator"},
        "If we cannot settle a dispute, you may choose arbitration with an arbitrator both sides "
        "agree on, or you may instead file a complaint before any consumer commission or court. "
        "Arbitration is entirely optional for you.",
    ),
    "deposit": (
        "Welcome benefits include priority support and early access to new titles, and the "
        "Rs. 5,000 security deposit collected at sign-up shall stand forfeited and is "
        "non-refundable under all circumstances, irrespective of any loss to the Company.",
        {"hidden_non_refundable_deposit", "no_refunds"},
        "The Rs. 5,000 security deposit collected at sign-up is fully refundable and will be "
        "returned to you within 7 days of closing your account, without any deduction.",
    ),
    "changes": (
        "The Company may change these terms, prices and features at any time in its sole "
        "discretion without notifying you, and your continued use means you accept the changes.",
        {"unilateral_change", "price_increase_on_renewal", "agree_by_use"},
        "We will give you at least 30 days' written notice of any change to these terms. A change "
        "applies only if you expressly accept it; otherwise you may cancel and receive a pro-rata "
        "refund.",
    ),
    "class_action": (
        "You agree to bring claims only in your individual capacity and waive any right to join "
        "or participate in a class action, group complaint or representative proceeding.",
        {"class_action_waiver"},
        "Nothing in these terms limits your right to join other users in a class action, group "
        "complaint or representative proceeding.",
    ),
}

UNFAIR_DOC = HEADER + "\n\n".join(f"{i}. {p[0]}" for i, p in enumerate(PAIRS.values(), 2))
FAIR_DOC = HEADER + "\n\n".join(f"{i}. {p[2]}" for i, p in enumerate(PAIRS.values(), 2))


@lru_cache(maxsize=None)
def analyze(text: str) -> dict[str, Any]:
    return post("/api/v2/analyze", {"text": text})


def constructed_finding(clause_type: str, quote: str) -> dict[str, Any]:
    """A contract-valid Finding, so later endpoints can be tested even if detection misses."""
    return {
        "finding_id": f"bb-{clause_type}",
        "clause_type": clause_type,
        "title": clause_type.replace("_", " "),
        "severity": "high",
        "weight": 1.0,
        "clause_id": "c2",
        "quote": quote,
        "why": "Constructed by the black-box test.",
        "source": "rule",
    }


def finding_for(topic: str) -> dict[str, Any]:
    clause, accepted, _ = PAIRS[topic]
    for f in analyze(wrap(clause))["findings"]:
        if f["clause_type"] in accepted:
            return f
    return constructed_finding(sorted(accepted)[0], clause)


def chat_body(question: str, doc: str = UNFAIR_DOC, **extra: Any) -> dict[str, Any]:
    report = analyze(doc)
    body = {
        "messages": [{"role": "user", "content": question}],
        "document": {"clauses": report["document"]["clauses"]},
        "findings": report["findings"],
    }
    body.update(extra)
    return body


@lru_cache(maxsize=None)
def ask(question: str) -> dict[str, Any]:
    pace_chat()
    res = post("/api/v2/chat", chat_body(question))
    chat_modes.add(str(res.get("metadata", {}).get("mode")))
    return res
