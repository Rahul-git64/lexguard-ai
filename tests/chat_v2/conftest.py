# ruff: noqa: E501
"""Fixtures for CC-6 chat tests: a fake provider (no network), a sample document and findings.

All names are fictional. The root conftest already blocks real models and network for every test.
"""

from __future__ import annotations

from collections.abc import Iterator

import pytest

from backend.app.v2 import llm
from backend.app.v2.llm.base import LLMError, Provider
from tests.api_v2.conftest import check, client  # noqa: F401

CLAUSES = [
    {"clause_id": "C1", "text": "Your subscription renews automatically every month and we will debit your card "
                                "without further notice."},
    {"clause_id": "C2", "text": "Any dispute shall be settled by arbitration in Mumbai by an arbitrator chosen by "
                                "Example Platform Pvt Ltd."},
    {"clause_id": "C3", "text": "We may share your personal data with our partners for marketing."},
]
FINDINGS = [
    {"finding_id": "f1", "clause_type": "auto_renewal_trap", "title": "Auto renewal", "severity": "high",
     "weight": 25, "clause_id": "C1", "quote": CLAUSES[0]["text"], "why": "Renews and charges you.", "source": "rule"},
    {"finding_id": "f2", "clause_type": "forced_arbitration", "title": "Arbitration", "severity": "medium",
     "weight": 15, "clause_id": "C2", "quote": CLAUSES[1]["text"], "why": "Private arbitration.", "source": "rule"},
]


def body(question: str, **extra: object) -> dict:
    return {"messages": [{"role": "user", "content": question}], "document": {"clauses": CLAUSES},
            "findings": FINDINGS, **extra}


class FakeProvider(Provider):
    """Scripted model. `reply` may be a string or a function(system, messages) -> string."""

    def __init__(self, reply: object = "", error: str | None = None, name: str = "fake", mode: str = "local",
                 chunk: int = 7) -> None:
        self.reply, self.error, self.name, self.mode, self.model, self.chunk = reply, error, name, mode, "fake-1", chunk
        self.calls: list[tuple[str, list[dict]]] = []

    def configured(self) -> bool:
        return True

    def _text(self, system: str, messages: list[dict]) -> str:
        self.calls.append((system, messages))
        if self.error:
            raise LLMError(self.error)
        return self.reply(system, messages) if callable(self.reply) else str(self.reply)

    def _complete(self, system: str, messages: list[dict], max_tokens: int) -> str:
        return self._text(system, messages)

    def _stream(self, system: str, messages: list[dict], max_tokens: int) -> Iterator[str]:
        text = self._text(system, messages)
        for i in range(0, len(text), self.chunk):
            yield text[i:i + self.chunk]


@pytest.fixture
def use_provider(monkeypatch):  # noqa: ANN001, ANN201
    """use_provider(fake, mode="local"|"api") installs a fake provider for that mode only."""
    def _install(fake: FakeProvider, mode: str = "local") -> FakeProvider:
        fake.mode = mode
        if mode == "local":
            monkeypatch.setattr(llm, "local_provider", lambda: fake)
        else:
            monkeypatch.setattr(llm, "api_provider", lambda: fake)
        return fake
    return _install
