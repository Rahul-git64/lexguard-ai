# UnTrap × Antigravity build kit

This kit builds UnTrap in **9 gated phases**. The Antigravity agent writes the code; a
script it cannot change decides whether each phase is good enough to move on.

```
Phase 0  Foundation & tooling
Phase 1  Dataset & leakage prevention          (proposal §5.1)
Phase 1b Hard test sets: 600+ challenge items + real-world probe, frozen
Phase 2  Features, LightGBM, thresholds, SHAP  (§5.2–5.4, §6.1–6.2)
Phase 3  Legal RAG + refusal guardrails        (§2.2, §5.5, §6.3)   → 9/9 E2E
Phase 4  Sprint 1: PDF + local OCR             (§7)                 → 12/12 E2E
Phase 5  Sprint 2: 4-agent orchestrator        (§4, §7)             → 15/15 E2E
Phase 6  Sprint 3: Chrome extension + web UI   (§7, §9)
Phase 7  Release readiness: "is it up to the mark?"
```

## What's inside

| Path | What it is | Who edits it |
|---|---|---|
| `AGENTS.md` | Workspace rules Antigravity loads on every request | You |
| `.agents/skills/phase-N-*/SKILL.md` | One skill per phase, run as `/phase-N-…` | You |
| `.agents/skills/gate-check/SKILL.md` | `/gate-check N` — runs a gate and explains failures | You |
| `gates/gate.py` | The gate runner | Nobody (read only) |
| `gates/thresholds.yaml` | The quality bar for every phase (~100 checks) | **You only** |
| `gates/thresholds.lock` | Hash that freezes the bar (created by `--lock`) | **You only** |
| `gates/signoffs/phase-N.yaml` | Manual checks that need a human | **You only** |
| `gates/REPORT_SCHEMAS.md` | JSON each eval script must write | You |
| `gates/reports/`, `gates/PROGRESS.md` | Gate results, rebuilt each run | The gate |

Skills are used instead of workflows because Antigravity has deprecated workflows in
favour of skills at `.agents/skills/<name>/SKILL.md`, invoked with `/<name>`. If your
Antigravity version predates skills, copy each `SKILL.md` to
`.agents/workflows/<name>.md` (older builds read `.agent/workflows/`).

## Setup (once) — see START-HERE.md for the detailed version

1. Create an empty project folder and open it in Antigravity as the workspace.
2. Unzip this kit into the folder root (so `AGENTS.md` and `.agents/` sit at the top).
3. Save your proposal as `docs/PROPOSAL.md`.
4. In Antigravity settings, use the review-driven mode: the agent should show you its
   Implementation Plan and ask before running terminal commands. You can relax command
   approval later for `pytest` and `python gates/gate.py`.
5. `pip install pyyaml` (the gate's only dependency).

## The loop for every phase

```
 you: /phase-N-…            agent: Implementation Plan  →  you review / edit / approve
                            agent: builds, writes tests + eval scripts, runs the gate
                            agent: Walkthrough with the gate table
 you: read gates/reports/phase-N.md
 you: do the manual checks, fill gates/signoffs/phase-N.yaml
 you: python gates/gate.py --phase N      ← run it yourself; trust this, not the chat
 PASS?  git commit + git tag phase-N-pass → next phase
 FAIL?  /gate-check N → choose fixes → re-run
```

Start each phase in a **new agent conversation** so old context doesn't leak in.

After Phase 0 passes the first time, run `python gates/gate.py --lock` yourself and commit
`gates/thresholds.lock`. From then on, any change to `thresholds.yaml` fails every gate
until you re-lock it deliberately. This stops the agent from "fixing" a failure by
lowering the bar.

## How a gate decides

- **MUST** checks block the phase. **SHOULD** checks give `PASS_WITH_WARNINGS`; write
  down why you accept each warning.
- Metric files in `reports/` must be **regenerated during the gate run**. A stale or
  hand-edited JSON fails. So every number comes from code you can rerun.
- Each phase requires all earlier gates to have passed under the current thresholds,
  so a regression in Phase 2 blocks Phase 5 until you re-run Phase 2's gate.
- Manual checks need `ok: true`, your name, a date and evidence (a file, link or note).

Check types: `exists`, `command`, `pytest` (parses JUnit XML: counts passed, fails on any
failure/error/skip), `metric` / `metric_each` (reads a JSON path, compares with
`>= <= == < > between subset in`), `grep_absent` (privacy, secrets, stale IDs),
`manual`, `phase_passed`.

## Fix these in the proposal before you build

The kit already applies these fixes in its rules and gates:

1. **Stale RBI ID.** §2.2 cites the *Digital Payments – E-mandate Framework, 2026*
   (21 April 2026), which consolidated and repealed the earlier e-mandate circulars, but
   the §4.2 example still uses `RBI-EMANDATE-2019-2022`. Phase 3 fails if that ID
   appears anywhere; use `RBI-EMANDATE-2026`.
2. **Kill-switch auto-fire.** The §4.2 example has `ARM_KILLSWITCH` with
   `requires_confirmation: false`. The kit requires a user click for every external
   action, not only borderline ones. That is safer and easier to defend.
3. **The "effective 0% FPR" argument (§6.1).** Arguing a label is wrong after you see the
   test result looks like moving the goalposts to an evaluator. Phase 1 relabels that row
   in the data with a logged reason, and Phase 2 reports whatever the rerun gives.
4. **Small test support.** 9 positives for two labels means one error moves F1 by about
   0.05. Phase 2 asks for a bootstrap confidence interval, and Phase 1 warns below 20
   positives per label.
5. **Absolute wording.** "Guarantee 100% citation grounding" and "zero-hallucination"
   claim more than a test can show. Phase 7 audits every number in the proposal against
   fresh reports and changes absolutes to measured statements ("0 leaks in 60 queries").
6. **Small inconsistencies.** Examples: Stage 2 latency is given as both "~25 ms" and
   "26.4 ms", and "9 statutes" doesn't match the list in §2.2. The Phase 7 claims audit
   catches these.

## If you already have Phases 1–3 built

Copy the kit into your existing repo, make your eval scripts write the JSON in
`gates/REPORT_SCHEMAS.md`, then run gates 0 → 3 in order. Whatever fails is your list of
gaps to fix before you start Sprint 1 (Phase 4).

## Final "up to the mark" check

Phase 7 passes only when:
- every earlier gate passes under the locked thresholds;
- every report regenerates from one command;
- every number in the proposal matches a fresh report;
- there are no secrets and no external hosts in runtime code;
- the full test suite is green;
- you have signed off a fresh-clone setup on a second machine and two demo rehearsals.

`gates/PROGRESS.md` is the scorecard to show your faculty.
