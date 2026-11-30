"""Phase 0 foundation smoke tests."""

from __future__ import annotations

import importlib
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app


def test_packages_import() -> None:
    """Core workspace packages import cleanly."""
    packages = [
        "data_pipeline",
        "ml_engine",
        "backend",
        "backend.app",
        "backend.app.api",
        "backend.app.guardrails",
        "backend.app.rag",
        "backend.app.ingestion",
        "backend.app.agent",
        "backend.app.main",
    ]
    for pkg in packages:
        module = importlib.import_module(pkg)
        assert module is not None


def test_gate_list_exits_zero(repo_root: Path) -> None:
    """Gate runner lists all phases cleanly with exit code 0."""
    proc = subprocess.run(
        [sys.executable, "gates/gate.py", "--list"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert "Phase 0:" in proc.stdout


def test_health_endpoint() -> None:
    """GET /api/v1/health returns status ok and version 0.1.0."""
    client = TestClient(app)
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "0.1.0"}
