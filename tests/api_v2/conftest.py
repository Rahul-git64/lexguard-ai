"""Fixtures for the /api/v2 contract tests: a test client and a validator built from api/openapi.yaml."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent.parent
SPEC = yaml.safe_load((ROOT / "api" / "openapi.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def client():  # noqa: ANN201
    from backend.app.main import app

    with TestClient(app) as c:  # runs the startup warm-up once
        yield c


def response_schema(path: str, method: str, status: str = "200") -> dict | None:
    resp = SPEC["paths"][path][method]["responses"][status]
    content = resp.get("content", {}).get("application/json")
    return content["schema"] if content else None


def validate(instance: object, schema: dict) -> None:
    """Validate `instance` against a schema from the contract (refs resolved against components)."""
    wrapped = {**schema, "components": SPEC["components"]}
    errors = sorted(
        Draft202012Validator(wrapped, format_checker=FormatChecker()).iter_errors(instance),
        key=lambda e: list(e.path),
    )
    assert not errors, "; ".join(f"{list(e.path)}: {e.message}" for e in errors[:5])


@pytest.fixture(scope="session")
def check():  # noqa: ANN201
    def _check(path: str, method: str, response, status: str = "200") -> None:
        assert response.status_code == int(status), response.text[:300]
        schema = response_schema(path, method, status)
        assert schema is not None
        validate(response.json(), schema)

    return _check


@pytest.fixture(scope="session")
def demo_texts() -> dict[str, str]:
    d = ROOT / "demo_docs"
    return {
        "fair": (d / "1_fair_streaming_terms.txt").read_text(encoding="utf-8"),
        "moderate": (d / "2_moderate_gym_membership.txt").read_text(encoding="utf-8"),
        "predatory": (d / "3_predatory_bnpl_loan.txt").read_text(encoding="utf-8"),
    }
