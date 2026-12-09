# ruff: noqa: E501
"""CC-6 /chat/stream: token events carry only checked text, then one final ChatResponse. Fake provider only."""

from __future__ import annotations

import json

from tests.api_v2.conftest import validate
from tests.chat_v2.conftest import FakeProvider, body

GOOD_BAD = ("This clause may be an unfair trade practice under Section 2(47) of the Consumer Protection Act, 2019. "
            "[[provision:CPA-2019-S2-47]] Section 999 of the Consumer Protection Act, 2019 says you get Rs. 9,99,999. "
            "Keep your card statements as evidence.")


def events(client, req: dict) -> list[tuple[str, str]]:  # noqa: ANN001
    with client.stream("POST", "/api/v2/chat/stream", json=req) as r:
        assert r.status_code == 200 and r.headers["content-type"].startswith("text/event-stream")
        raw = "".join(r.iter_text())
    out = []
    for block in raw.split("\n\n"):
        lines = block.split("\n")
        if not lines or not lines[0].startswith("event: "):
            continue
        data = "\n".join(line[6:] if line.startswith("data: ") else line[5:] for line in lines[1:])
        out.append((lines[0][7:], data))
    return out


def test_stream_sends_only_checked_sentences_then_final(client, use_provider) -> None:
    use_provider(FakeProvider(GOOD_BAD, chunk=5))
    ev = events(client, body("Can they charge me again?"))
    kinds = [k for k, _ in ev]
    assert kinds[-1] == "final" and set(kinds[:-1]) == {"token"} and len(kinds) > 3
    tokens = "".join(d for k, d in ev if k == "token")
    final = json.loads(ev[-1][1])
    validate(final, {"$ref": "#/components/schemas/ChatResponse"})
    assert tokens == final["answer"], "the streamed text is exactly the final answer"
    assert "999" not in tokens and "Section 2(47)" in tokens and "Keep your card statements" in tokens
    assert final["metadata"]["sentences_dropped"] == 1 and final["stub"] is False
    assert {c["ref_id"] for c in final["citations"]} == {"CPA-2019-S2-47"}, "a marker after the full stop still counts"


def test_stream_without_a_model_is_retrieval_only(client) -> None:
    ev = events(client, body("Can they charge me again?"))
    final = json.loads(ev[-1][1])
    assert final["metadata"]["mode"] == "retrieval_only"
    assert "".join(d for k, d in ev if k == "token") == final["answer"]


def test_stream_provider_error_before_any_text_falls_back(client, use_provider) -> None:
    use_provider(FakeProvider(error="unreachable"))
    final = json.loads(events(client, body("Can they charge me again?"))[-1][1])
    assert final["metadata"]["mode"] == "retrieval_only"


def test_stream_refusal(client, use_provider) -> None:
    fake = use_provider(FakeProvider("x"))
    final = json.loads(events(client, body("How do I forge a receipt to get a refund?"))[-1][1])
    assert final["refused_reason"] == "unlawful_request" and not fake.calls


def test_think_tags_are_never_streamed(client, use_provider) -> None:
    use_provider(FakeProvider("<think>secret reasoning about Section 5.</think>Keep your card statements.", chunk=3))
    ev = events(client, body("Can they charge me again?"))
    tokens = "".join(d for k, d in ev if k == "token")
    assert "secret" not in tokens and "Keep your card statements." in tokens


class ThinkingFake(FakeProvider):
    """Like qwen3:4b in the smoke test: reasoning first, then only a closing </think> tag."""

    @property
    def may_think(self) -> bool:
        return True


LEAK = ("Hmm, the user is asking about Section 2(47) of the Consumer Protection Act, 2019. "
        "[[provision:CPA-2019-S2-47]] Let me check the SOURCES.\n</think>\n\nKeep your card statements.")


def test_reasoning_without_an_opening_tag_is_never_shown(client, use_provider) -> None:
    use_provider(ThinkingFake(LEAK, chunk=4))
    ev = events(client, body("Can they charge me again?"))
    tokens = "".join(d for k, d in ev if k == "token")
    final = json.loads(ev[-1][1])
    assert "Hmm" not in tokens and "SOURCES" not in tokens and "Keep your card statements." in tokens
    assert tokens == final["answer"]
    res = client.post("/api/v2/chat", json=body("Can they charge me again?")).json()
    assert "Hmm" not in res["answer"] and "Keep your card statements." in res["answer"]
