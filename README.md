# UnTrap

Local-first, explainable multi-agent system for detecting, explaining (via exact TreeSHAP), legally grounding (under Indian statutes), and remediating predatory clauses in consumer contracts.

See [`docs/PROPOSAL.md`](docs/PROPOSAL.md) for the full system architecture and evaluation benchmarks.

## Quick Setup

### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt -r requirements-dev.txt
python -m ruff check .
python -m pytest tests/test_smoke.py -q
python gates/gate.py --phase 0
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt -r requirements-dev.txt
python -m ruff check .
python -m pytest tests/test_smoke.py -q
python gates/gate.py --phase 0
```

## Running the API Locally

```bash
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Health check: `GET http://127.0.0.1:8000/api/v1/health`
