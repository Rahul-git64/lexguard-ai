"""Clearly-marked sample responses for endpoints that are not built yet (CC-4..CC-7).

Everything here is obviously fake sample text. No realistic-looking case, statute or forum is
ever returned, so sample data cannot be mistaken for legal information (AGENT_RULES_V2 section 4).
"""

from __future__ import annotations

from backend.app.api.v2.mapping import DISCLAIMER

SAMPLE_URL = "https://example.org/sample"
SAMPLE_CASE_ID = "sample-case"


def guidance(finding_id: str) -> dict[str, object]:
    return {
        "finding_id": finding_id,
        "laws": [{
            "statute_id": "SAMPLE-STATUTE",
            "name": "SAMPLE STATUTE - not a real law",
            "provision": "SAMPLE PROVISION",
            "plain_english": "Sample text only. Real legal guidance is not built yet.",
            "source_url": SAMPLE_URL,
            "verified": "pending",
        }],
        "possible_actions": [{
            "action": "SAMPLE ACTION - not real advice",
            "forum_id": "sample-forum",
            "forum_name": "SAMPLE FORUM - not a real forum",
            "how_to_file": "Sample text.",
            "link": SAMPLE_URL,
            "deadline": "Sample deadline text.",
            "cost_note": "Sample text.",
            "steps": ["Sample step 1.", "Sample step 2."],
        }],
        "if_signed": {
            "immediate_steps": ["Sample step."],
            "evidence_to_keep": ["Sample evidence item."],
            "can_be_avoided": "Sample text only.",
        },
        "negotiation_tips": ["Sample tip."],
        "related_case_ids": [SAMPLE_CASE_ID],
        "disclaimer": DISCLAIMER,
        "stub": True,
    }


def case_summary() -> dict[str, object]:
    return {
        "case_id": SAMPLE_CASE_ID,
        "title": "SAMPLE CASE - not a real case",
        "forum": "SAMPLE FORUM",
        "forum_type": "consumer_commission",
        "date": "1970-01-01",
        "citation": "SAMPLE CITATION",
        "outcome": "Sample outcome text only.",
        "penalty": "Sample penalty text only.",
        "relevance": 0.0,
        "matched_passage": "Sample passage - not from a real case.",
        "source_url": SAMPLE_URL,
    }


def case_search() -> dict[str, object]:
    return {
        "results": [case_summary()],
        "note": "Sample data: the case library is not built yet.",
        "disclaimer": DISCLAIMER,
        "stub": True,
    }


def case_detail() -> dict[str, object]:
    return {
        **case_summary(),
        "summary": "Sample summary - not a real case.",
        "key_passages": ["Sample passage - not from a real case."],
        "statute_ids": [],
        "clause_types": [],
        "stub": True,
    }


def chat() -> dict[str, object]:
    return {
        "answer": "SAMPLE ANSWER - grounded chat is not built yet. This is placeholder text, not advice.",
        "citations": [],
        "grounded": False,
        "suggested_questions": ["Sample question?"],
        "disclaimer": DISCLAIMER,
        "stub": True,
    }


def draft(draft_type: str) -> dict[str, object]:
    return {
        "title": f"SAMPLE DRAFT ({draft_type}) - not a real document",
        "body_markdown": (
            "SAMPLE DRAFT\n\nTo: [OTHER PARTY]\n\nThis is placeholder text. Drafting is not built yet."
        ),
        "citations": [],
        "placeholders": ["[OTHER PARTY]"],
        "disclaimer": DISCLAIMER,
        "stub": True,
    }
