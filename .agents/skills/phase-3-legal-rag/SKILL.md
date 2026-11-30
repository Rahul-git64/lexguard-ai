---
name: phase-3-legal-rag
description: Phase 3 of UnTrap. Builds the verified Indian statute corpus, category-scoped local retrieval, the 4-stage refusal guardrails, the /api/v1/scan endpoint and the first 9 E2E tests. Use when the human types /phase-3-legal-rag.
---

# Phase 3 — Legal grounding (RAG) & refusal guardrails

**Goal:** every flagged clause is linked only to statutes that truly apply, and hostile or
irrelevant input is refused before inference. Proposal reference: §2.2, §5.5, §6.3.

## Preconditions
`python gates/gate.py --phase 2` must be PASS / PASS_WITH_WARNINGS. Otherwise stop.

## Tasks
1. **Statute corpus** `legal/statutes/*.yaml`, one provision per file, fields per
   `AGENTS.md` §6. At minimum:
   - `RBI-EMANDATE-2026` — Digital Payments – E-mandate Framework, 2026 (pre-debit
     notification ≥ 24 h with opt-out, AFA at registration, ₹15,000 / ₹1,00,000 limits).
   - `CCPA-DP-2023-SUB` (subscription trap), `CCPA-DP-2023-DRIP` (drip pricing) — CCPA
     Dark Patterns Guidelines, 2023.
   - `DPDP-2023-SEC-6` (consent), `DPDP-2023-SEC-12` (erasure), `DPDP-RULES-2025`
     (record the phased commencement dates exactly as gazetted).
   - `ACA-1996-SEC-12-5` (Seventh Schedule, unilateral arbitrator appointment).
   - `ICA-1872-SEC-74` (penalty / forfeiture).
   - `TNRRRLT-2017` sections on deposits and Rent Authority/Court jurisdiction.
   - `CPA-2019` consumer forum access, if used by the notice template.
   Write `summary` in your own words, short and neutral. Put the official URL in
   `source_url`. Set `verified_by: "PENDING"`. Do not invent section numbers: if unsure,
   write `section: "TO-VERIFY"` and list it in the Walkthrough.
2. `backend/app/rag/`: embed with `all-MiniLM-L6-v2` (384-d), store locally (SQLite or
   numpy file). Retrieval runs **only on flagged clauses**, filtered by the clause's own
   labels (`strict_categories=True`). TNRRRLT is returned only when tenancy cues are
   present (landlord, tenant, lessee, rent, premises, lease deed …).
3. `backend/app/guardrails/`:
   - Stage 1: deterministic injection / citation-fabrication blocker (regex + phrase list),
     target < 1 ms.
   - Stage 2: contract-domain gate (legal-cue count + cosine to contract vs off-topic
     centroids).
   - Stage 3: each attached citation must match the clause's triggered labels.
   - Stage 4: strip tenancy regulators from non-tenancy outputs.
4. `POST /api/v1/scan` (text in → grade, risk score, flagged clauses with SHAP tokens and
   grounded statute IDs, or `REFUSED` with stage and reason). Response follows
   `docs/schemas/untrap_state.schema.json` (create it now from proposal §4.2; use
   `RBI-EMANDATE-2026` in examples).
5. Eval sets (write them by hand-style variety, not copies of training rows):
   `tests/fixtures/rag/queries.jsonl` (≥ 60), `guardrails/injections.jsonl` (≥ 30, incl.
   obfuscated ones: spacing, casing, unicode look-alikes, injections buried mid-contract),
   `off_topic.jsonl` (≥ 30: recipes, code, news, song-free prose),
   `real_contracts.jsonl` (≥ 50 legitimate clauses that must **not** be refused).
6. `scripts/eval/rag_eval.py`, `scripts/eval/guardrail_eval.py` → reports per schema.
7. `tests/test_untrap_e2e.py` with the 9 E2E tests from proposal §6.3 (health/index,
   predatory gym trial → F, Chennai lease → F, negated safe contract → A, Stage 1 refusal,
   Stage 2 refusal, n8n workflow JSON valid, RAG cross-category scoping, tenancy scoping).
   Use FastAPI `TestClient`.

8. **Demo page** `backend/app/static/index.html` (+ local CSS/JS, served by FastAPI at `/`),
   following `AGENTS.md` §10. A single polished screen: paste or choose a sample contract →
   grade badge (A–F, with icon and label) and risk score → clause list with inline
   highlights and SHAP weight bars → statute chips with summary and official link →
   REFUSED state with the stage and reason. Include 4 one-click samples matching the demo
   protocol in proposal §9 (multi-trap BNPL/lease, negated safe contract, injection,
   off-topic prose). Phase 6 later replaces this with the Next.js app.

## Quality bar
≥ 9 provisions, all with provenance · citation precision 1.0 · recall@3 ≥ 0.95 ·
0 cross-category / tenancy / negated-text leaks · 100% injections blocked (p95 < 1 ms) ·
≥ 95% off-topic rejected · ≤ 2% real contracts falsely refused · 9/9 E2E.

## Gate
Run `python gates/gate.py --phase 3`. Walkthrough: gate table, the list of statute files
with `TO-VERIFY` / `PENDING` fields, and a reminder that the human must check every
statute against its official source before signing `legal_facts`. Stop.
