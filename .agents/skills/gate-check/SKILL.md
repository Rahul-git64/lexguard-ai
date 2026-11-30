---
name: gate-check
description: Runs the UnTrap quality gate for a phase, explains every failing check in plain language and proposes honest fixes without touching the gate, thresholds, sign-offs or reports. Use when the human types /gate-check followed by a phase number, or asks whether a phase is up to the mark.
---

# Gate check

1. Determine the phase number N from the request. If none was given, read
   `gates/PROGRESS.md` and use the first phase that is not PASS.
2. Run `python gates/gate.py --phase N` and wait for it to finish.
3. Read `gates/reports/phase-N.md`.
4. Report to the human, in this order:
   - Verdict line (PASS / PASS_WITH_WARNINGS / FAIL) and MUST / SHOULD counts.
   - For each failing MUST check: what it measures, the actual vs required value, the most
     likely root cause (look at the code and data, not just the number), and a concrete fix.
   - For each failing SHOULD check: same, shorter, and whether it is reasonable to accept
     the warning for now.
   - Manual items still unsigned, with exactly what the human must look at to sign them.
5. Do not change anything yet. Ask the human which fixes to apply.

## Never
- Edit `gates/thresholds.yaml`, `gates/thresholds.lock`, `gates/gate.py`,
  `gates/signoffs/*`, `gates/reports/*` or `reports/*.json`.
- Run `python gates/gate.py --lock`.
- Suggest lowering a threshold as a fix. If a threshold seems wrong, explain why and let
  the human decide.
