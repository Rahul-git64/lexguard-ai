# STATUS — Claude Code

## Task CC-2 — backend v2 skeleton (2026-12-02) · status: review

**Built**
- `backend/app/api/v2/` (`models.py`, `mapping.py`, `stubs.py`, `router.py`), mounted at
  `/api/v2` in `main.py`. Models are hand-written (no generator installed) and checked
  against `api/openapi.yaml` by the tests.
- **Real:** `/analyze`, `/health`, `/config`, `/knowledge/clause-types`.
  - `/analyze` maps `lexguard.analyze` to `Report`: stable `clause_id` (`c001`…), hashed
    `finding_id`, 16 clause types (15 from DESIGN §1a plus `other_concern` for LLM-verified
    points), severity cut-offs (high ≥ 20, medium 10–19, low < 10), SHAP `reasons`,
    `mitigated`, `statute_ids`, `band`, `document.clauses`, `meta`. `include_summary=false`
    skips the LLM. Refusals are HTTP 422 `Refusal` (`not_a_contract`, `prompt_injection`,
    `unreadable`, `too_long`, `empty`).
  - `/config` lists `local` only when Ollama is reachable. `api` mode is not offered yet.
- **Stubs** (`"stub": true`, text starts `SAMPLE`): `/findings/guidance`, `/cases/search`,
  `/cases/{id}` (only `sample-case`; others 404), `/chat`, `/chat/stream` (real SSE: `token`
  events then `final`), `/draft`. No realistic-looking case, statute or forum.
- CORS: `http://localhost:3000` plus `LEXGUARD_ALLOWED_ORIGINS`.
- `docs/v2/API_RUN.md`; `scripts/v2_measure_rss.py` → `reports/v2_api_rss.json`.
- The 5 CC-1 proposals in `CONTRACT_CHANGES.md` are set to `accepted`.

**Files changed:** the package above; `backend/app/main.py` (CORS, router);
`backend/app/lexguard.py` (additive only: `analyze()` also returns `clauses`, model findings
carry `shap_tokens`; v1 callers ignore them); `tests/api_v2/` (4 files); the docs listed.

**Tests:** `pytest tests` → **44 passed** (24 new in `tests/api_v2`, 20 existing).
Every endpoint's response validates against `api/openapi.yaml`; the three `demo_docs` texts
score in the order fair < moderate < predatory (looks_okay / read_carefully / think_twice);
a recipe gives 422 `not_a_contract`; an injection gives 422 `prompt_injection`; SSE
framing and CORS are checked; v1 `/api/v1/analyze`, `/api/v1/health` and `/` still work.
`ruff` is clean for the new files (two long lines in `main.py` were already there).

**Memory (`reports/v2_api_rss.json`, Windows, Python 3.13):** **217.5 MB** after start-up
and **220.4 MB** after one `/analyze` (first call 32.9 ms). That is under the 512 MB
budget, with no transformer and no Ollama in the process. Re-measure on the Linux Docker
image in AG-4.

**Open problems**
- The warm-up uses FastAPI `on_event`, deprecated (a warning, no failure).
- `llm_mode: "api"` returns `summary.status: "failed"` until CC-6.
- Scores come from the v1 model; the known weaknesses in `docs/DEMO_SPECTRUM.md` still apply
  (e.g. the Roblox "data selling" false positive).
- `datamodel-code-generator` was not installed; models are hand-written.

**What the human must do**
1. Review and merge `v2/backend` (this branch) into master when satisfied.
2. Tell Antigravity the API is ready for AG-3 wiring (stubs show `stub: true`).
3. Say "go CC-3" to start real-data collection.
