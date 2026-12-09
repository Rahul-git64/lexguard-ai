"""LLM provider layer (CC-6): which provider serves a request, and which modes /config may offer.

- `llm_mode: "local"` -> Ollama on this machine (if reachable).
- `llm_mode: "api"`   -> exactly one hosted provider, chosen by the server: UNTRAP_LLM_API_PROVIDER = groq
                         (default) | gemini. Listed only when configured (key + data-terms confirmation).
- no llm_mode         -> local if reachable, otherwise no model (retrieval_only). Never "api" by default.
There is no fallback from one provider to another: a request is only ever sent to the provider the user
selected. If it fails, chat answers in retrieval_only mode instead.
"""

from __future__ import annotations

import os
import time

from backend.app.v2.llm.base import LLMError, Provider
from backend.app.v2.llm.providers import API_PROVIDERS, OllamaProvider

__all__ = ["LLMError", "Provider", "api_provider", "api_provider_name", "available_modes", "local_model",
           "local_provider", "resolve"]

_local_cache: dict[str, object] = {"t": -1e9, "model": None}


def local_model() -> str | None:
    """Ollama model name if reachable (cached 15 s so /health and /config stay cheap)."""
    now = time.monotonic()
    if now - float(_local_cache["t"]) > 15:  # type: ignore[arg-type]
        from backend.app import lexguard

        _local_cache.update(t=now, model=lexguard.pick_model())
    return _local_cache["model"]  # type: ignore[return-value]


def local_provider() -> Provider | None:
    m = local_model()
    return OllamaProvider(m) if m else None


def api_provider_name() -> str | None:
    name = (os.environ.get("UNTRAP_LLM_API_PROVIDER") or "groq").strip().lower()
    return name if name in API_PROVIDERS else None


def api_provider() -> Provider | None:
    name = api_provider_name()
    if name is None:
        return None
    p = API_PROVIDERS[name]()
    return p if p.configured() else None


def available_modes() -> list[str]:
    return [m for m, p in (("local", local_provider), ("api", api_provider)) if p() is not None]


def resolve(llm_mode: str | None) -> Provider | None:
    if llm_mode == "api":
        return api_provider()
    return local_provider()  # "local" or not given: never send to a hosted provider unless asked
