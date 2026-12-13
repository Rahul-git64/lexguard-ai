"""Runs last: it uses up the chat quota for a minute."""

from __future__ import annotations

import json

from helpers import chat_body, chat_modes, request


def test_chat_rate_limit_returns_429() -> None:
    print("chat modes seen:", sorted(chat_modes))
    body = chat_body("How do I cancel?")
    for i in range(30):
        status, _, payload = request("POST", "/api/v2/chat", body)
        if status == 429:
            assert isinstance(json.loads(payload).get("detail"), str)
            print("429 after", i, "requests in the burst")
            return
        assert status == 200, (status, payload[:300])
    raise AssertionError("30 quick requests and never a 429")
