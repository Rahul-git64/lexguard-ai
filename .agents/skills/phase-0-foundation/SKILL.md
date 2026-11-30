---
name: phase-0-foundation
description: Phase 0 of UnTrap. Sets up the repository skeleton, Python tooling, smoke tests and the eval-script folder so later phases have a clean base. Use when the human types /phase-0-foundation.
---

# Phase 0 — Foundation & tooling

**Goal:** an empty-but-working repo that every later phase builds on, with linting,
tests and the gate runner working.

## Preconditions
- `docs/PROPOSAL.md` exists (the human copied the proposal there).
- `gates/` folder from the kit exists. Do not modify it.

## Tasks
1. Create the folder layout from `AGENTS.md` §3 with `__init__.py` files for
   `data_pipeline/`, `ml_engine/`, `backend/app/` (+ `api/`, `guardrails/`, `rag/`,
   `ingestion/`, `agent/`), and an empty `reports/.gitkeep`, `scripts/eval/`.
2. `pyproject.toml` with project metadata, ruff config (line length 110, py311),
   pytest config (`testpaths = ["tests"]`, marker `slow`).
3. Use the existing `.venv` virtual environment (create it with `python -m venv .venv` if
   missing). `requirements.txt` (runtime: lightgbm, shap, scikit-learn, numpy, pandas, scipy,
   fastapi, uvicorn, pydantic, sentence-transformers, pymupdf, pytesseract, opencv-python-headless,
   pyyaml) and `requirements-dev.txt` (pytest, ruff, httpx, jsonschema). Pin versions that
   install cleanly together on the human's machine; run the install and record the result.
4. `.gitignore`: `data/raw/`, `artifacts/`, `.venv/`, `node_modules/`, `gates/.tmp/`,
   `__pycache__/`. Keep `reports/` and `gates/reports/` tracked.
5. `tests/conftest.py` with a `repo_root` fixture; `tests/test_smoke.py` with at least two
   tests: packages import, and `python gates/gate.py --list` exits 0.
6. `backend/app/main.py`: FastAPI app with `GET /api/v1/health` returning
   `{"status": "ok", "version": "0.1.0"}`, plus a test for it in `test_smoke.py`.
7. `README.md` stub: setup commands for Windows and macOS/Linux (venv, pip install,
   `python gates/gate.py --phase 0`).
8. `git init` if needed and commit `phase-0: skeleton`.

## Do not
- Do not write data, model, RAG or UI code yet.
- Do not edit anything under `gates/`.

## Verify yourself before the gate
- `python -m ruff check .` is clean.
- `python -m pytest tests/test_smoke.py -q` is green.

## Gate
Run `python gates/gate.py --phase 0`. Paste the table from `gates/reports/phase-0.md`
into your Walkthrough. Tell the human:
- if `gates/thresholds.lock` does not exist yet, to run `python gates/gate.py --lock`
  themselves, commit `gates/thresholds.lock`, and re-run the gate;
- which manual items in `gates/signoffs/phase-0.yaml` need their sign-off.

Stop here. Do not start Phase 1.
