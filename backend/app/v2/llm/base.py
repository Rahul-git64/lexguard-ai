# ruff: noqa: E501
"""Provider interface (CC-6). One shape for local (Ollama) and hosted (Groq, Gemini) models.

A provider takes a system prompt plus chat messages ({role: user|assistant, content}) and returns text, either
whole (`complete`) or as pieces (`stream`). Every failure is an `LLMError` whose message is a short kind such as
"timeout" or "auth": never a URL, header, key, prompt or model output.
"""

from __future__ import annotations

from collections.abc import Iterator

RETRYABLE = frozenset({"timeout", "server_error", "unreachable"})
MAX_TOKENS = 700


class LLMError(Exception):
    """kind: not_configured | timeout | unreachable | auth | rate_limited | server_error | bad_request | bad_response"""

    def __init__(self, kind: str) -> None:
        super().__init__(kind)
        self.kind = kind


class Provider:
    name = "base"
    mode = "local"  # contract LlmMode: local | api
    model = ""
    timeout = 30.0

    def configured(self) -> bool:  # pragma: no cover - overridden
        return False

    # subclasses implement these two
    def _complete(self, system: str, messages: list[dict], max_tokens: int) -> str:  # pragma: no cover
        raise NotImplementedError

    def _stream(self, system: str, messages: list[dict], max_tokens: int) -> Iterator[str]:  # pragma: no cover
        raise NotImplementedError

    def complete(self, system: str, messages: list[dict], max_tokens: int = MAX_TOKENS) -> str:
        """One retry on timeout / server error / connection failure; other errors fail at once."""
        for attempt in (0, 1):
            try:
                return self._complete(system, messages, max_tokens)
            except LLMError as e:
                if attempt or e.kind not in RETRYABLE:
                    raise
        raise LLMError("server_error")  # pragma: no cover

    def stream(self, system: str, messages: list[dict], max_tokens: int = MAX_TOKENS) -> Iterator[str]:
        """Retries once only if nothing was received yet (a half-sent answer is never repeated)."""
        for attempt in (0, 1):
            started = False
            try:
                for piece in self._stream(system, messages, max_tokens):
                    if piece:
                        started = True
                        yield piece
                return
            except LLMError as e:
                if started or attempt or e.kind not in RETRYABLE:
                    raise

    @property
    def may_think(self) -> bool:
        """True for reasoning models that can emit hidden reasoning ending with a </think> tag."""
        return False

    def describe(self) -> dict[str, str]:
        return {"provider": self.name, "model": self.model, "mode": self.mode}
