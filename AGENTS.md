# UnTrap — workspace rules for the coding agent

You are building **UnTrap**: a local-first system that flags predatory clauses in Indian
consumer contracts, explains each flag with TreeSHAP, grounds it in Indian statutes, and
proposes remedies. The full proposal is `docs/PROPOSAL.md`. Read it before any phase.

The project is built **one phase at a time**. Each phase is a skill (`/phase-0-foundation`
… `/phase-7-release`) and ends with a gate: `python gates/gate.py --phase N`.

## 1. Phase discipline (non-negotiable)

1. Work only on the phase you were invoked for. Do not start code for a later phase.
2. Before writing code, produce an Implementation Plan artifact listing files, tests and
   eval scripts, and wait for the human to approve it.
3. A phase is done **only** when `python gates/gate.py --phase N` prints `PASS` or
   `PASS_WITH_WARNINGS`. Never say a phase is complete otherwise.
4. When the gate fails, fix the code, the data or the tests honestly. Then re-run the gate.
   After three failed attempts on the same check, stop and report to the human with the
   gate report, what you tried and what you think is wrong.
5. End every phase with a Walkthrough artifact: what was built, the gate report table,
   every SHOULD warning with a reason, and the manual sign-off items the human must do.

## 2. Files you must never edit

- `gates/thresholds.yaml`, `gates/thresholds.lock`, `gates/gate.py` — the quality bar is
  owned by the human. If you believe a threshold is wrong, say so in the walkthrough.
- `gates/signoffs/*.yaml` — manual sign-offs are the human's. Never set `ok: true`.
- `gates/reports/*` and `reports/*.json` — written only by scripts. Never hand-edit.
- `docs/PROPOSAL.md` numbers — update only in Phase 7 from fresh reports.

Never weaken a test to make it pass: no deleting asserts, no `skip`/`xfail`, no
loosening tolerances, no special-casing fixture inputs in production code.

## 3. Repository layout

```
data_pipeline/     fetch_and_verify.py, build_splits.py, schema.py
data/raw/          downloaded corpora (git-ignored)
data/processed/    train.jsonl, val.jsonl, test.jsonl
ml_engine/         features.py, train.py, thresholds.py, explain.py, predict.py
artifacts/model/   serialized models, vectorizer, thresholds.json (+ metadata)
legal/statutes/    one YAML per provision, with provenance
backend/app/       FastAPI app: api/, guardrails/, rag/, ingestion/, agent/
scripts/eval/      one script per report in reports/  (see gates/REPORT_SCHEMAS.md)
reports/           generated JSON only
tests/             unit + E2E tests; fixtures in tests/fixtures/
web/               Next.js 14 app
extension/         Manifest V3 extension (TypeScript), Playwright eval
n8n/               killswitch.json workflow export
docs/              PROPOSAL.md, DATA_CARD.md, MODEL_CARD.md, THREATS.md, DEMO_SCRIPT.md
gates/             gate runner — read only for you
```

## 4. Engineering standards

- Python 3.11+, type hints, `ruff` clean. Pin dependencies in `requirements.txt` /
  `requirements-dev.txt`.
- Seed 42 for every random operation. Training and evaluation must be reproducible.
- Labels (exact ids): `auto_renewal_trap`, `data_selling`, `forced_arbitration`,
  `hidden_non_refundable_deposit`.
- **No test-set leakage.** Thresholds, early stopping and feature choices use train/val
  only. The test split is read in exactly one place: `scripts/eval/eval_model.py`.
- Every eval script writes the JSON schema in `gates/REPORT_SCHEMAS.md` exactly.
- Tests use small fixtures and run fast; mark anything over 30 s as `@pytest.mark.slow`
  and keep it out of the gate's selection unless the gate names it.

## 5. Local-first and privacy

- Runtime code (backend, ml_engine, extension) runs fully offline on CPU. No cloud LLMs,
  no cloud OCR, no telemetry, no analytics, no remote fonts or CDNs in the extension.
- The only allowed network destinations at runtime are `localhost` / `127.0.0.1`
  (the backend and the local n8n instance).
- Downloading datasets and model weights is allowed only in `data_pipeline/` and setup
  scripts, never at request time.
- Never log full contract text at INFO level; log hashes and lengths.

## 6. Legal accuracy

- Cite only statute IDs that exist in `legal/statutes/`. Never invent section numbers,
  dates, circular numbers or case names — in code, prompts, notices or docs.
- Each statute YAML has: `id`, `title`, `section`, `category`, `jurisdiction`,
  `summary`, `source_url` (official site), `verified_on`, `verified_by`, `status`.
  Leave `verified_by` as `"PENDING"` — a human fills it after checking the source.
- The RBI e-mandate entry is the **Digital Payments – E-mandate Framework, 2026**
  (RBI/CO.DPSS.POLC.No.S56/02.14.003/2026-27, 21 April 2026), which consolidated and
  repealed the earlier circulars. Use ID `RBI-EMANDATE-2026`, not a 2019–2022 ID.
- Tamil Nadu tenancy law (TNRRRLT) applies only to clauses with explicit tenancy cues.
- Every generated notice or redline carries the disclaimer in `docs/DISCLAIMER.md`
  ("informational, not legal advice").

## 7. Safety of automated actions

- Nothing leaves the machine and no webhook fires (n8n kill-switch, emails, erasure
  requests) without an explicit user click. `requires_confirmation` defaults to `true`
  for every external action, not only borderline ones.
- Extracted amounts, dates and vendor names must appear verbatim in the source text;
  the Verifier drops anything else.

## 8. Antigravity working style

- Prefer small, reviewable commits: one per completed task in the plan, message
  `phase-N: <what>`.
- Use the browser agent only for Phase 6 fixture testing and documentation lookups.
- When unsure about a requirement, read `docs/PROPOSAL.md` first, then ask the human.
  Do not guess legal facts.
