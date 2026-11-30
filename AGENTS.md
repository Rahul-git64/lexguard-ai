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
artifacts/model/   serialized LightGBM models, vectorizer, thresholds.json (+ metadata)
artifacts/transformer/  ONNX INT8 transformer + tokenizer + MANIFEST.json
notebooks/         Colab notebooks (training, LLM data help) + run cards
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

## 8. Training on Google Colab Pro (GPU) — inference stays local

- GPU training (transformers, LLM data help) runs in notebooks under `notebooks/`, opened
  in Colab Pro. Each notebook: pins package versions in its first cell, sets seed 42,
  reads the **same** `data/processed/*.jsonl` splits (uploaded or pulled from Drive),
  logs hyperparameters, and writes a `run_card.json` (model id, commit, data SHA-256s,
  metrics on val, training time, GPU type).
- Model selection and early stopping use **val only**. The test split is scored once, by
  `scripts/eval/*` on the local machine, against the exported model.
- Every model that ships is exported for CPU: ONNX + dynamic INT8 quantisation
  (`optimum` / `onnxruntime`), saved in `artifacts/transformer/` with its SHA-256 in
  `artifacts/transformer/MANIFEST.json`. Local inference must not need a GPU or internet.
- Never commit model weights or datasets to git; commit notebooks, run cards and manifests.

## 9. LLM policy

- **No cloud LLM APIs anywhere** (privacy claim).
- **Colab, training data only:** an open-weight instruct model may draft *extra training
  clauses* (paraphrases, euphemistic data-selling, negated hard negatives). Rules: train
  split only, never val/test; each row tagged `source: "llm_synth"` with model id and
  prompt id; deduplicate against val/test; a human audits a 100-row sample before use;
  report metrics **with and without** synthetic rows.
- **Local runtime (Phase 5+, optional):** a small quantised open-weight model (≈3–4B,
  Q4, llama.cpp or Ollama) may rewrite explanations into plain English or polish notice
  text. Its output passes the Verifier: every statute ID and number must already exist in
  the grounded state, otherwise the template version is shown. The deterministic template
  path always works without the LLM.

## 10. Design standard (web, extension, docs)

- Calm, credible, legal-tech look: one neutral palette plus one accent, and a separate
  severity scale (A→F) that also uses icons and labels, never colour alone. Light and dark modes.
- Typography: one self-hosted sans for UI (e.g. Inter) and one mono for clause text and
  numbers. Clear hierarchy, generous spacing, 8-px grid, max line length ~75 characters.
- Highlight flagged clause text inline, with SHAP tokens shown as subtle weighted
  underlines. Statute citations are chips that link to the official source.
- Accessibility: WCAG AA contrast, full keyboard use, visible focus, `prefers-reduced-motion`.
- No CDNs, remote fonts or trackers. Everything is bundled locally.
- Every screen the human will see gets a screenshot in the Walkthrough.

## 11. Antigravity working style

- Prefer small, reviewable commits: one per completed task in the plan, message
  `phase-N: <what>`.
- Use the browser agent only for Phase 6 fixture testing and documentation lookups.
- When unsure about a requirement, read `docs/PROPOSAL.md` first, then ask the human.
  Do not guess legal facts.
