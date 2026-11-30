---
name: phase-7-release
description: Phase 7 of UnTrap. Final release-readiness check that answers "is the product up to the mark": all gates re-verified, every number in the proposal audited against fresh reports, privacy and secret scans, docs and demo rehearsal. Use when the human types /phase-7-release.
---

# Phase 7 — Release readiness

**Goal:** prove the whole product meets the bar at once, and that the proposal states only
numbers the code reproduces today. Proposal: §6, §8, §9.

## Preconditions
Every earlier gate must be PASS / PASS_WITH_WARNINGS under the current thresholds. If any
is stale or failing, re-run that gate first and fix regressions before continuing.

## Tasks
1. `scripts/eval/run_all.py`: runs every eval script in order (data_report, eval_model,
   bench_latency, shap_check, rag_eval, guardrail_eval, ocr_eval, agent_eval) and exits
   non-zero if any fails. (The extension eval is run by its own npm script.)
2. `docs/claims.yaml`: one entry for every number in `docs/PROPOSAL.md` (§2.3, §5, §6,
   §9) → `{claim, report, path, stated, tolerance}`. Aim for ≥ 25 entries.
3. `scripts/eval/claims_audit.py` → `reports/claims_audit.json`. Then update
   `docs/PROPOSAL.md` so every stated number equals the fresh report (keep 4 decimals for
   metrics, 1–2 for latency). Fix internal inconsistencies you find — e.g. a latency
   stated as both "~25 ms" and "26.4 ms", or statute IDs that differ between sections.
   Soften absolute wording that the evidence cannot carry ("guarantee", "100%",
   "zero-hallucination") into measured statements ("0 leaks in N test queries").
4. Docs: `README.md` (setup on a fresh machine, run backend, load extension, run gates,
   run demo), `docs/THREATS.md` (current failure cases with numbers: negation window,
   data_selling recall, OCR noise, regulatory change, small test support),
   `docs/DEMO_SCRIPT.md` (the 4 scenarios in §9 with commands, expected outputs and
   timings), `docs/DISCLAIMER.md`.
5. Remove dead code, debug prints and TODOs that refer to finished work. Make sure no
   runtime file contains an external URL or a secret.
6. Tag-ready: everything committed, `git status` clean.

## Quality bar
All earlier gates current · every report regenerates from one command · 0 claim
mismatches across ≥ 25 claims · no secrets · no external hosts in runtime code ·
full test suite green · clean-clone and demo rehearsal signed off by the human.

## Gate
Run `python gates/gate.py --phase 7`. Walkthrough: the final scorecard (copy
`gates/PROGRESS.md`), the claims-audit summary, every SHOULD warning across all phases
with its reason, and the remaining human sign-offs (clean clone on a second machine,
two demo rehearsals). When the human has signed those and the gate passes, the product
is ready for evaluation.
