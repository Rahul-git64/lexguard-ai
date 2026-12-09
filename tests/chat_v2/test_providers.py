# ruff: noqa: E501
"""CC-6 provider layer: selection, /config, request shapes, retries, and keys never leaking. No network."""

from __future__ import annotations

import io
import json
import logging
import urllib.error

import pytest

from backend.app.v2 import llm
from backend.app.v2.llm import http
from backend.app.v2.llm.base import LLMError
from backend.app.v2.llm.providers import GeminiProvider, GroqProvider, OllamaProvider
from tests.chat_v2.conftest import FakeProvider, body

FAKE_KEY = "TEST-ONLY-NOT-A-KEY-0123456789"


class FakeResponse(io.BytesIO):
    def __enter__(self):  # noqa: ANN204
        return self

    def __exit__(self, *a) -> None:  # noqa: ANN002
        self.close()


class FakeNet:
    """Stands in for urllib's urlopen. Records requests; replies with scripted bodies or errors."""

    def __init__(self, *replies: object) -> None:
        self.replies, self.requests = list(replies), []

    def __call__(self, req, timeout: float):  # noqa: ANN001, ANN204
        self.requests.append({"url": req.full_url, "headers": {k.lower(): v for k, v in req.header_items()},
                              "body": json.loads(req.data), "timeout": timeout})
        r = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        if isinstance(r, int):
            raise urllib.error.HTTPError(req.full_url, r, "error " + FAKE_KEY, {}, io.BytesIO(FAKE_KEY.encode()))
        if isinstance(r, BaseException):
            raise r
        return FakeResponse(r if isinstance(r, bytes) else json.dumps(r).encode())


@pytest.fixture
def groq_env(monkeypatch):  # noqa: ANN001, ANN201
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    monkeypatch.setenv("UNTRAP_GROQ_ZDR", "1")


# --------------------------------------------------------------------------- selection and /config
def test_no_mode_means_local_never_api(monkeypatch, use_provider) -> None:
    api = use_provider(FakeProvider("x"), "api")
    assert llm.resolve(None) is None, "no local model and no llm_mode: no provider (retrieval_only)"
    local = use_provider(FakeProvider("y"), "local")
    assert llm.resolve(None) is local and llm.resolve("local") is local
    assert llm.resolve("api") is api


def test_hosted_providers_need_key_and_data_terms_confirmation(monkeypatch) -> None:
    assert llm.api_provider() is None
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    assert llm.api_provider() is None, "a key alone is not enough: ZDR must be confirmed"
    monkeypatch.setenv("UNTRAP_GROQ_ZDR", "1")
    assert isinstance(llm.api_provider(), GroqProvider) and llm.available_modes() == ["api"]
    monkeypatch.setenv("UNTRAP_LLM_API_PROVIDER", "gemini")
    assert llm.api_provider() is None, "only the configured provider is used, never another one"
    monkeypatch.setenv("GEMINI_API_KEY", FAKE_KEY)
    assert llm.api_provider() is None, "Gemini needs the paid-tier confirmation"
    monkeypatch.setenv("UNTRAP_GEMINI_PAID", "1")
    assert isinstance(llm.api_provider(), GeminiProvider)
    monkeypatch.setenv("UNTRAP_LLM_API_PROVIDER", "some-free-tier")
    assert llm.api_provider() is None


def test_config_and_health_list_only_available_modes(client, check, monkeypatch, use_provider) -> None:
    r = client.get("/api/v2/config")
    check("/api/v2/config", "get", r)
    assert r.json()["llm_modes"] == []
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    monkeypatch.setenv("UNTRAP_GROQ_ZDR", "1")
    use_provider(FakeProvider("x"), "local")
    r = client.get("/api/v2/config")
    check("/api/v2/config", "get", r)
    assert r.json()["llm_modes"] == ["local", "api"] and r.json()["llm_api_provider"] == "groq"
    assert FAKE_KEY not in r.text
    h = client.get("/api/v2/health")
    check("/api/v2/health", "get", h)
    comps = h.json()["components"]
    assert comps["chat"] == "ok" and comps["llm_api"] == "ok" and FAKE_KEY not in h.text


# --------------------------------------------------------------------------- request shapes (fake network)
def test_groq_request_shape_and_parsing(monkeypatch, groq_env) -> None:
    net = FakeNet({"choices": [{"message": {"content": "Hello."}}]})
    monkeypatch.setattr(http, "urlopen", net)
    assert GroqProvider().complete("SYS", [{"role": "user", "content": "Q"}]) == "Hello."
    (req,) = net.requests
    assert req["url"] == "https://api.groq.com/openai/v1/chat/completions" and FAKE_KEY not in req["url"]
    assert req["headers"]["authorization"] == "Bearer " + FAKE_KEY
    assert req["body"]["messages"][0] == {"role": "system", "content": "SYS"} and req["body"]["seed"] == 42


def test_groq_stream_parsing(monkeypatch, groq_env) -> None:
    sse = b'data: {"choices":[{"delta":{"content":"Hel"}}]}\n\ndata: {"choices":[{"delta":{"content":"lo."}}]}\n\ndata: [DONE]\n\n'
    monkeypatch.setattr(http, "urlopen", FakeNet(sse))
    assert "".join(GroqProvider().stream("S", [{"role": "user", "content": "Q"}])) == "Hello."


def test_gemini_key_goes_in_a_header_not_the_url(monkeypatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", FAKE_KEY)
    monkeypatch.setenv("UNTRAP_GEMINI_PAID", "1")
    net = FakeNet({"candidates": [{"content": {"parts": [{"text": "Hi."}]}}]})
    monkeypatch.setattr(http, "urlopen", net)
    assert GeminiProvider().complete("SYS", [{"role": "user", "content": "Q"}]) == "Hi."
    (req,) = net.requests
    assert FAKE_KEY not in req["url"] and req["headers"]["x-goog-api-key"] == FAKE_KEY
    assert req["body"]["systemInstruction"]["parts"][0]["text"] == "SYS"


def test_ollama_keeps_qwen3_reasoning_out_of_the_answer(monkeypatch) -> None:
    # qwen3:4b is thinking-only: think=true makes Ollama put the reasoning in `thinking`, which is never used
    nd = (b'{"message":{"thinking":"Hmm, secret reasoning","content":""},"done":false}\n'
          b'{"message":{"content":"Hi"},"done":false}\n{"message":{"content":" there."},"done":true}\n')
    net = FakeNet(nd)
    monkeypatch.setattr(http, "urlopen", net)
    p = OllamaProvider("qwen3:4b", url="http://127.0.0.1:11434")
    assert "".join(p.stream("S", [{"role": "user", "content": "Q"}])) == "Hi there."
    req = net.requests[0]
    assert req["body"]["think"] is True and req["url"].startswith("http://127.0.0.1")
    assert req["body"]["options"]["num_predict"] > 700, "room for the hidden reasoning"
    assert "think" not in OllamaProvider("llama3.2:3b")._body("S", [], 10, False)


# --------------------------------------------------------------------------- retries and failures
def test_one_retry_on_timeout_then_a_clear_error(monkeypatch, groq_env) -> None:
    net = FakeNet(TimeoutError("slow"))
    monkeypatch.setattr(http, "urlopen", net)
    with pytest.raises(LLMError) as e:
        GroqProvider().complete("S", [{"role": "user", "content": "Q"}])
    assert e.value.kind == "timeout" and len(net.requests) == 2
    net2 = FakeNet(TimeoutError("slow"), {"choices": [{"message": {"content": "ok"}}]})
    monkeypatch.setattr(http, "urlopen", net2)
    assert GroqProvider().complete("S", [{"role": "user", "content": "Q"}]) == "ok"


def test_auth_and_rate_limit_are_not_retried(monkeypatch, groq_env) -> None:
    for code, kind in ((401, "auth"), (429, "rate_limited")):
        net = FakeNet(code)
        monkeypatch.setattr(http, "urlopen", net)
        with pytest.raises(LLMError) as e:
            GroqProvider().complete("S", [{"role": "user", "content": "Q"}])
        assert e.value.kind == kind and len(net.requests) == 1
        assert FAKE_KEY not in str(e.value) and e.value.__cause__ is None and e.value.__suppress_context__


def test_key_never_appears_in_logs_errors_or_responses(client, monkeypatch, groq_env, caplog) -> None:
    monkeypatch.setattr(http, "urlopen", FakeNet(401))
    caplog.set_level(logging.DEBUG)
    r = client.post("/api/v2/chat", json=body("Can they charge me again?", llm_mode="api"))
    assert r.status_code == 200 and r.json()["metadata"]["mode"] == "retrieval_only"
    assert FAKE_KEY not in r.text
    assert all(FAKE_KEY not in rec.getMessage() and FAKE_KEY not in str(rec.args) for rec in caplog.records)
    with client.stream("POST", "/api/v2/chat/stream", json=body("Can they charge me again?", llm_mode="api")) as s:
        assert FAKE_KEY not in "".join(s.iter_text())
    for name in ("GroqProvider", "GeminiProvider"):
        p = GroqProvider() if name == "GroqProvider" else GeminiProvider()
        assert FAKE_KEY not in repr(vars(p)), "providers never store the key"


def test_a_request_goes_only_to_the_selected_provider(client, use_provider) -> None:
    local = use_provider(FakeProvider("Local answer."), "local")
    api = use_provider(FakeProvider(error="server_error"), "api")
    r = client.post("/api/v2/chat", json=body("Can they charge me again?", llm_mode="api"))
    assert r.json()["metadata"]["mode"] == "retrieval_only", "an api failure never falls back to another model"
    assert api.calls and not local.calls
    api.calls.clear()
    client.post("/api/v2/chat", json=body("Can they charge me again?", llm_mode="local"))
    assert local.calls and not api.calls


def test_groq_default_is_gpt_oss_with_reasoning_hidden(monkeypatch, groq_env) -> None:
    net = FakeNet({"choices": [{"message": {"content": "Answer.", "reasoning": "secret"}}]})
    monkeypatch.setattr(http, "urlopen", net)
    p = GroqProvider()
    assert p.model == "openai/gpt-oss-20b"
    assert p.complete("S", [{"role": "user", "content": "Q"}]) == "Answer."
    b = net.requests[0]["body"]
    assert b["include_reasoning"] is False and b["reasoning_effort"] == "low"
    assert "reasoning_format" not in b and "max_tokens" not in b and b["max_completion_tokens"] > 700
    # streaming: only delta.content is read, a separate delta.reasoning is ignored
    sse = (b'data: {"choices":[{"delta":{"reasoning":"thinking"}}]}\n\n'
           b'data: {"choices":[{"delta":{"content":"Hi."}}]}\n\ndata: [DONE]\n\n')
    monkeypatch.setattr(http, "urlopen", FakeNet(sse))
    assert "".join(p.stream("S", [{"role": "user", "content": "Q"}])) == "Hi."
    monkeypatch.setenv("UNTRAP_GROQ_MODEL", "some-other-model")
    assert "max_tokens" in GroqProvider()._body("S", [], 10, False)
