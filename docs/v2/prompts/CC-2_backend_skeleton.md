=== MODEL CHECK — do this before anything else ===
Required: Claude Sonnet 5.5 · Thinking: Medium
1. Reply with ONLY this line, filling in your model name:
   "MODEL CHECK — I am running as <your model name>. Required: Claude Sonnet 5.5, Medium. Please confirm the model picker shows exactly this (yes/no)."
2. Then STOP. Do not read files, plan or run commands until the human replies "yes".
3. If you are not Claude Sonnet 5.5, reply "MODEL MISMATCH — please switch to Claude Sonnet 5.5 (Medium) and resend this prompt" and stop.
4. If the human replies anything other than "yes", stop.
=== END MODEL CHECK ===

# Task CC-2 — backend v2 skeleton (contract first)

Repo `C:\Untrap-main`, branch `v2/backend`. First rebase on `master`: the contract is now
`2.0.0-draft.2` (CC-1's 5 proposals accepted — see `docs/v2/DECISIONS.md`); set those 5 rows in
`docs/v2/CONTRACT_CHANGES.md` to `accepted`. Read `docs/v2/AGENT_RULES_V2.md`,
`api/openapi.yaml`, `docs/v2/DESIGN.md`, and `backend/app/main.py`, `backend/app/lexguard.py`.

Goal: every `/api/v2` endpoint in the contract exists and returns schema-valid JSON today, so
the web app can connect. `/analyze` is real; the rest are clearly marked stubs.

## Do
1. `backend/app/api/v2/` package: pydantic models matching `api/openapi.yaml` exactly (generate
   with `datamodel-code-generator` if it installs; otherwise write them by hand and rely on the
   contract test below), and a router mounted in `main.py` at `/api/v2`. Keep v1 routes and the
   current pages working.
2. `/analyze`: call the existing `lexguard.analyze` and map it to `Report`:
   stable `clause_id`s, `finding_id`s, `clause_type` ids, severity from weight
   (define and document the cut-offs), verbatim `quote`, `why`, `source`, SHAP `reasons`,
   `mitigated`, `statute_ids`, `band` / `band_label`, `document.clauses`, `meta`, `disclaimer`.
   `include_summary=false` must skip the LLM. Guardrail refusals → HTTP 422 `Refusal`.
3. `/health`, `/config`, `/knowledge/clause-types`: real (from existing labels and rules).
4. `/findings/guidance`, `/cases/search`, `/cases/{id}`, `/chat`, `/chat/stream`, `/draft`:
   stubs with `"stub": true`. Stub content must be obviously sample text — for example a case
   titled "SAMPLE CASE — not a real case" with `source_url` "https://example.org/sample" — never
   a realistic-looking fake case, statute or forum. `/chat/stream` must emit real SSE events
   (`token`… then `final`) so streaming UI can be built.
5. CORS for `http://localhost:3000` and an env var `LEXGUARD_ALLOWED_ORIGINS`.
6. Tests in `tests/api_v2/`: every endpoint's response validates against `api/openapi.yaml`
   (use `openapi-core` or `jsonschema`); `/analyze` on the three files in `demo_docs/`
   (text) gives scores in the same order as `docs/DEMO_SPECTRUM.md`; a non-contract text gives
   422; v1 `/api/v1/analyze` still works.
7. `docs/v2/API_RUN.md`: how to start the API and example `curl` calls.
8. Measure the API process memory (RSS) after start-up and after one `/analyze`; record both
   in STATUS (it decides the hosting tier).

## Don't
- Don't touch `web/`, `deploy/`, `gates/`, `api/openapi.yaml`.
- Don't add real legal content yet (that is CC-4/CC-5).

Finish: tests pass (paste summary), update `docs/v2/STATUS_claude_code.md` and your TASKS rows
(CC-2 → review), commit `CC-2: v2 API skeleton`, then say
"Task CC-2 done — please relay STATUS_claude_code.md to Claude." and stop.
