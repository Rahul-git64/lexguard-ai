"""FastAPI entrypoint for UnTrap."""

from __future__ import annotations

from fastapi import FastAPI

APP_VERSION = "0.1.0"

app = FastAPI(
    title="UnTrap API",
    description="Local-first detection and statutory grounding of predatory clauses under Indian law.",
    version=APP_VERSION,
)


@app.get("/api/v1/health")
def health_check() -> dict[str, str]:
    """Return service health and API version."""
    return {"status": "ok", "version": APP_VERSION}
