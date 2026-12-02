# Running the LexGuard AI v2 API

Contract: `api/openapi.yaml` (2.0.0-draft.2). Code: `backend/app/api/v2/`.
The v1 routes (`/api/v1/*`) and the pages at `/` and `/classic` still work.

## Start

From the repo root, with the project virtual environment:

```powershell
.venv\Scripts\python.exe -m uvicorn backend.app.main:app --port 8000
```

Interactive docs: http://127.0.0.1:8000/docs (the v2 routes are under `/api/v2`).

Environment variables
| Variable | Meaning |
|---|---|
| `LEXGUARD_ALLOWED_ORIGINS` | Extra CORS origins, comma-separated. `http://localhost:3000` is always allowed |
| `UNTRAP_OLLAMA_URL` | Ollama address (default `http://127.0.0.1:11434`) |
| `UNTRAP_LLM` | Force a specific Ollama model name |

## What is real and what is a stub

| Endpoint | State |
|---|---|
| `GET /api/v2/health`, `GET /api/v2/config`, `GET /api/v2/knowledge/clause-types` | real |
| `POST /api/v2/analyze` | real (text, PDF or image; guardrail refusals are HTTP 422 `Refusal`) |
| `POST /api/v2/findings/guidance` | **real** (CC-4): deterministic, from the knowledge graph in `legal/kg/v1/`; `claim_value_inr` picks the Commission level, `signed` switches `if_signed`; extras `steps`, `note`, `related_guidelines`, `references`, `kg_version` |
| `/cases/search`, `GET /cases/{id}`, `/chat`, `/chat/stream`, `/draft` | **stub**: `"stub": true` plus text starting `SAMPLE` |

The only case id the stub knows is `sample-case`; any other id returns 404.
`/chat/stream` sends real Server-Sent Events: several `event: token` blocks (`data:` is a text
chunk), then one `event: final` (`data:` is the ChatResponse JSON).

### Severity and band
`severity` comes from the finding weight: **high** ≥ 20, **medium** 10–19, **low** < 10 (a model
finding reduced by the safeguard check is weight 4, so low). `band`: score < 25 `looks_okay`,
< 55 `read_carefully`, otherwise `think_twice`. IDs: `clause_id` is `c001`, `c002`, …;
`finding_id` is a hash of clause type + clause id, so the same document gives the same ids.

## Example calls

```powershell
curl http://127.0.0.1:8000/api/v2/health
curl http://127.0.0.1:8000/api/v2/config
curl http://127.0.0.1:8000/api/v2/knowledge/clause-types
```

Analyse pasted text without the language-model summary (instant):

```powershell
curl -X POST http://127.0.0.1:8000/api/v2/analyze -H "Content-Type: application/json" -d "{\"text\": \"QuickRupee may change these terms, fees and interest rates at any time without notice. Any dispute shall be decided by a sole arbitrator appointed by QuickRupee. All dues are collected automatically through your e-NACH mandate.\", \"include_summary\": false}"
```

Analyse a PDF (base64):

```powershell
$b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes("demo_docs\3_predatory_bnpl_loan.pdf"))
@{ file_b64 = $b64; filename = "loan.pdf"; include_summary = $false } | ConvertTo-Json | Set-Content body.json
curl -X POST http://127.0.0.1:8000/api/v2/analyze -H "Content-Type: application/json" --data-binary "@body.json"
```

A refusal (not a contract) returns HTTP 422: `{"reason": "not_a_contract", "message": "..."}`.

Stubs:

```powershell
curl http://127.0.0.1:8000/api/v2/cases/sample-case
curl -N -X POST http://127.0.0.1:8000/api/v2/chat/stream -H "Content-Type: application/json" -d "{\"messages\": [{\"role\": \"user\", \"content\": \"Can I cancel?\"}], \"document\": {\"clauses\": []}}"
```

## Tests and measurements

```powershell
.venv\Scripts\python.exe -m pytest tests\api_v2 -q
.venv\Scripts\python.exe scripts\v2_measure_rss.py     # writes reports\v2_api_rss.json
```

Tests validate every response against `api/openapi.yaml` itself (JSON Schema with the contract's
component schemas), so a drift between code and contract fails a test.
