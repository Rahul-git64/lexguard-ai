---
name: phase-5-agents
description: Phase 5 (Sprint 2) of UnTrap. Formalises the 4-agent state machine (Gatekeeper, Legal Grounding, Remediation Planner, Verifier Gate), entity extraction, remedy drafting and the n8n kill-switch payload with human confirmation. Use when the human types /phase-5-agents.
---

# Phase 5 — Sprint 2: Multi-agent orchestrator & Verifier Gate

**Goal:** turn verdicts into safe, verified actions. Every citation and every number in
an action must be provably from Agent 2's output and the source text, and nothing external
happens without the user's click. Proposal: §4, §7 Sprint 2.

## Preconditions
`python gates/gate.py --phase 4` must be PASS / PASS_WITH_WARNINGS. Core stays frozen.

## Tasks
1. `backend/app/agent/state.py`: pydantic `UnTrapState` matching
   `docs/schemas/untrap_state.schema.json` (proposal §4.2). Each agent reads and returns
   the state; no hidden globals.
2. `backend/app/agent/orchestrator.py`: deterministic state machine
   Gatekeeper → (exit silently on REFUSED / A / B) → Legal Grounding → Remediation
   Planner → Verifier. Plain Python; no LLM calls.
3. `backend/app/agent/planner.py` (Agent 3):
   - Entity extractor (regex + rules): vendor name, INR amounts (₹, Rs., INR, lakh
     notation, commas), billing cycle, trial length in days, renewal date. Each entity
     keeps its character span in the source.
   - Actions: `ARM_KILLSWITCH` (payload for `POST /api/v1/subscriptions` and the 7-node
     n8n 48-hour workflow), `DRAFT_ERASURE_NOTICE` (DPDP §12), `DRAFT_REDLINE`
     (deposit / arbitration counter-clauses), `DRAFT_DISPUTE_NOTICE`.
   - Templates live in `backend/app/agent/templates/`, cite only grounded IDs, and include
     `docs/DISCLAIMER.md` text.
   - `requires_confirmation = True` on every action that leaves the machine.
4. `backend/app/agent/verifier.py` (Agent 4) — deterministic invariants:
   (a) every statute ID in actions ⊆ Agent 2's grounded IDs;
   (b) every extracted entity's text equals `source[span]` exactly;
   (c) any label probability in [0.40, 0.65] sets `hitl_required = True`;
   (d) external actions without `requires_confirmation = True` are rejected.
   Failures remove the action and add an `audit_notes` entry; they never crash the request.
5. Wire `/api/v1/scan` and `/scan/file` to return `planned_actions` and
   `verification_report`. Add `POST /api/v1/actions/{id}/confirm` — the only path that
   can fire the n8n webhook (to `localhost`).
6. `n8n/killswitch.json`: the 7-node workflow export (webhook → schedule 48 h before
   renewal → local notification → …). Document import steps in README.
7. Eval data: `tests/fixtures/agents/entities.jsonl` (≥ 30 labelled clauses with gold
   spans, incl. tricky formats like "Rs 2,499/- per quarter", "₹1.2 lakh"),
   fabricated-citation mutations (≥ 20: unknown IDs, right ID wrong category, TNRRRLT on a
   SaaS clause, altered amounts), borderline cases.
8. `scripts/eval/agent_eval.py` → `reports/agent_eval.json` per schema. Run each input
   twice to compute `determinism_rate`.
9. Tests: `tests/test_agents.py` (≥ 10) and 3 new E2E tests (entity extraction accuracy,
   fabricated-citation rejection, borderline HITL). Total E2E: 15.

## Quality bar
Schema-valid 100% · entity F1 ≥ 0.95 · 0 verbatim violations · 100% fabricated citations
rejected · 100% HITL compliance · 0 external actions without confirmation · 15/15 E2E.

## Gate
Run `python gates/gate.py --phase 5`. Walkthrough: gate table, one full `UnTrapState`
example for a Grade F contract, and 2 generated notices for the human to read. Stop.
