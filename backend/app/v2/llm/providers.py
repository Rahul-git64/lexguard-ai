# ruff: noqa: E501
"""The three providers (CC-6): ollama (local), groq and gemini (hosted, "api" mode).

Keys are read from the environment at call time (GROQ_API_KEY, GEMINI_API_KEY) and sent only in a header.
A hosted provider counts as configured only when its key is set AND the human has confirmed the data terms:
  UNTRAP_GROQ_ZDR=1     Zero Data Retention is ON in the Groq console (Data Controls)
  UNTRAP_GEMINI_PAID=1  the Gemini key belongs to a paid-tier project (never the free tier with user documents)
The code cannot check either setting, so it asks the human to state them.
Model names come from UNTRAP_GROQ_MODEL / UNTRAP_GEMINI_MODEL; the defaults are placeholders to confirm
against the provider's current model list.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

from backend.app.v2.llm import http
from backend.app.v2.llm.base import LLMError, Provider

TEMPERATURE = 0.2
SEED = 42
THINK_BUDGET = 1500  # extra tokens for a reasoning model's hidden thinking


def _env(name: str) -> str:
    return (os.environ.get(name) or "").strip()


def _need(name: str) -> str:
    v = _env(name)
    if not v:
        raise LLMError("not_configured")
    return v


# --------------------------------------------------------------------------- ollama (local)
class OllamaProvider(Provider):
    name, mode = "ollama", "local"

    def __init__(self, model: str, url: str | None = None, timeout: float | None = None) -> None:
        from backend.app.lexguard import OLLAMA_URL

        self.model = model
        self.url = (url or OLLAMA_URL).rstrip("/")
        self.timeout = timeout or float(_env("UNTRAP_LOCAL_LLM_TIMEOUT") or 240)

    def configured(self) -> bool:
        return bool(self.model)

    @property
    def reasons(self) -> bool:
        """Reasoning models (qwen3:4b is thinking-only: with think=false it writes its reasoning into the
        answer). With think=true Ollama returns the reasoning in a separate `thinking` field, which we
        never read or pass on, and `content` holds only the answer."""
        return self.model.startswith(("qwen3", "deepseek-r1"))

    def _body(self, system: str, messages: list[dict], max_tokens: int, stream: bool) -> dict:
        budget = max_tokens + (THINK_BUDGET if self.reasons else 0)
        body = {"model": self.model, "messages": [{"role": "system", "content": system}, *messages], "stream": stream,
                "options": {"temperature": TEMPERATURE, "num_predict": budget, "seed": SEED}}
        if self.reasons:
            body["think"] = True  # keep reasoning out of `content`
        return body

    def _complete(self, system: str, messages: list[dict], max_tokens: int) -> str:
        d = http.post_json(self.url + "/api/chat", self._body(system, messages, max_tokens, False), {}, self.timeout)
        try:
            return str(d["message"]["content"])
        except (KeyError, TypeError):
            raise LLMError("bad_response") from None

    def _stream(self, system: str, messages: list[dict], max_tokens: int) -> Iterator[str]:
        for line in http.post_lines(self.url + "/api/chat", self._body(system, messages, max_tokens, True), {}, self.timeout):
            if not line.strip():
                continue
            d = http.loads(line)
            if d.get("error"):
                raise LLMError("server_error")
            yield str((d.get("message") or {}).get("content") or "")
            if d.get("done"):
                return


# --------------------------------------------------------------------------- groq (hosted, OpenAI-compatible)
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
# llama-3.1-8b-instant was shut down on 16 Aug 2026 (Groq deprecations page); Groq recommends gpt-oss-20b.
GROQ_DEFAULT_MODEL = "openai/gpt-oss-20b"  # override with UNTRAP_GROQ_MODEL
GROQ_REASONING_BUDGET = 1500  # extra completion tokens: reasoning may count against the limit (docs do not say)


class GroqProvider(Provider):
    name, mode = "groq", "api"

    def __init__(self, timeout: float | None = None) -> None:
        self.model = _env("UNTRAP_GROQ_MODEL") or GROQ_DEFAULT_MODEL
        self.timeout = timeout or float(_env("UNTRAP_API_LLM_TIMEOUT") or 30)

    def configured(self) -> bool:
        return bool(_env("GROQ_API_KEY")) and _env("UNTRAP_GROQ_ZDR") == "1"

    def _headers(self) -> dict[str, str]:
        if not self.configured():
            raise LLMError("not_configured")
        return {"Authorization": "Bearer " + _need("GROQ_API_KEY")}

    @property
    def reasons(self) -> bool:
        return "gpt-oss" in self.model or "qwen3" in self.model

    def _body(self, system: str, messages: list[dict], max_tokens: int, stream: bool) -> dict:
        body = {"model": self.model, "messages": [{"role": "system", "content": system}, *messages],
                "temperature": TEMPERATURE, "seed": SEED, "stream": stream}
        if "gpt-oss" in self.model:
            # Groq docs: reasoning_format is NOT supported for gpt-oss; include_reasoning=false drops the
            # reasoning text from the response; reasoning_effort low|medium|high. Use max_completion_tokens.
            body.update(include_reasoning=False, reasoning_effort="low",
                        max_completion_tokens=max_tokens + GROQ_REASONING_BUDGET)
        else:
            body["max_tokens"] = max_tokens
        return body

    def _complete(self, system: str, messages: list[dict], max_tokens: int) -> str:
        d = http.post_json(GROQ_URL, self._body(system, messages, max_tokens, False), self._headers(), self.timeout)
        try:
            return str(d["choices"][0]["message"]["content"] or "")
        except (KeyError, IndexError, TypeError):
            raise LLMError("bad_response") from None

    def _stream(self, system: str, messages: list[dict], max_tokens: int) -> Iterator[str]:
        for line in http.post_lines(GROQ_URL, self._body(system, messages, max_tokens, True), self._headers(), self.timeout):
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                return
            d = http.loads(data)
            try:
                yield str(d["choices"][0]["delta"].get("content") or "")
            except (KeyError, IndexError, TypeError, AttributeError):
                raise LLMError("bad_response") from None


# --------------------------------------------------------------------------- gemini (hosted, paid tier only)
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:{method}"
GEMINI_DEFAULT_MODEL = "gemini-2.5-flash"  # confirm in Google AI Studio; override with UNTRAP_GEMINI_MODEL


class GeminiProvider(Provider):
    name, mode = "gemini", "api"

    def __init__(self, timeout: float | None = None) -> None:
        self.model = _env("UNTRAP_GEMINI_MODEL") or GEMINI_DEFAULT_MODEL
        self.timeout = timeout or float(_env("UNTRAP_API_LLM_TIMEOUT") or 30)

    def configured(self) -> bool:
        return bool(_env("GEMINI_API_KEY")) and _env("UNTRAP_GEMINI_PAID") == "1"

    def _headers(self) -> dict[str, str]:
        if not self.configured():
            raise LLMError("not_configured")
        return {"x-goog-api-key": _need("GEMINI_API_KEY")}  # header, never a ?key= URL parameter

    def _body(self, system: str, messages: list[dict], max_tokens: int) -> dict:
        return {"systemInstruction": {"parts": [{"text": system}]},
                "contents": [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
                             for m in messages],
                "generationConfig": {"temperature": TEMPERATURE, "maxOutputTokens": max_tokens, "seed": SEED}}

    @staticmethod
    def _text(d: dict) -> str:
        try:
            return "".join(str(p.get("text") or "") for p in d["candidates"][0]["content"]["parts"])
        except (KeyError, IndexError, TypeError, AttributeError):
            raise LLMError("bad_response") from None

    def _complete(self, system: str, messages: list[dict], max_tokens: int) -> str:
        url = GEMINI_URL.format(model=self.model, method="generateContent")
        return self._text(http.post_json(url, self._body(system, messages, max_tokens), self._headers(), self.timeout))

    def _stream(self, system: str, messages: list[dict], max_tokens: int) -> Iterator[str]:
        url = GEMINI_URL.format(model=self.model, method="streamGenerateContent") + "?alt=sse"
        for line in http.post_lines(url, self._body(system, messages, max_tokens), self._headers(), self.timeout):
            if line.startswith("data:") and line[5:].strip():
                yield self._text(http.loads(line[5:].strip()))


API_PROVIDERS: dict[str, type[Provider]] = {"groq": GroqProvider, "gemini": GeminiProvider}
