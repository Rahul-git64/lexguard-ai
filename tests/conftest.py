"""Shared pytest fixtures for UnTrap."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def repo_root() -> Path:
    """Return the absolute path to the repository root."""
    return Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def _no_real_llm(monkeypatch):  # noqa: ANN001, ANN202
    """CC-6: tests never reach a real model. No local Ollama, no hosted keys, and the provider HTTP layer
    raises if anything tries to open a connection. Tests that need a model install a fake provider."""
    from backend.app.v2 import llm
    from backend.app.v2.llm import http

    for k in ("GROQ_API_KEY", "GEMINI_API_KEY", "UNTRAP_GROQ_ZDR", "UNTRAP_GEMINI_PAID",
              "UNTRAP_LLM_API_PROVIDER"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(llm, "local_model", lambda: None)

    def _blocked(*a, **k):  # noqa: ANN002, ANN003, ANN202
        raise AssertionError("a test tried to open a network connection to an LLM")

    monkeypatch.setattr(http, "urlopen", _blocked)
    monkeypatch.setenv("UNTRAP_CHAT_RATE_PER_MIN", "0")
