# LexGuard AI v2 — rules for every agent (Claude Code and Antigravity)

Read this file, `docs/v2/PLAN.md`, `docs/v2/TASKS.md` and `api/openapi.yaml` before any task.
These rules add to `AGENTS.md`; where they conflict, this file wins for v2 work. The
`gates/` rules in `AGENTS.md` still apply in full: never edit `gates/`, never set sign-offs.

## 0. Model check (first thing in every prompt)

Every task prompt starts with a MODEL CHECK block naming the required model and thinking
level. Do exactly what it says: reply with the one-line check, then STOP and wait for the
human's "yes". Do not read files, plan or run anything before that. If you are not the
required model, say MODEL MISMATCH and stop. (You may not be able to see your own thinking
level; the human confirms it from the model picker.)

## 1. Who owns what (never write outside your area)

| Area | Owner |
|---|---|
| `backend/`, `ml_engine/`, `data/`, `legal/`, `scripts/`, `tests/` (Python) | Claude Code |
| `web/` (Next.js app), `deploy/`, `tests/e2e/` (Playwright) | Antigravity |
| `api/openapi.yaml`, `docs/v2/PLAN.md`, `docs/v2/AGENT_RULES_V2.md` | Human only |
| `docs/v2/TASKS.md` | Both may update **only the Status and Notes columns of their own rows** |
| `docs/v2/STATUS_claude_code.md` / `docs/v2/STATUS_antigravity.md` | Each agent its own |
| `docs/v2/CONTRACT_CHANGES.md` | Both may append proposals; never edit the contract itself |

Need something from the other side? Append a request to `docs/v2/REQUESTS.md`
(`date | from | to | request | blocking? `) and carry on with what you can.

## 2. Git

- Claude Code works on branch `v2/backend`; Antigravity on `v2/frontend`. Never commit to
  `master`. The human merges.
- Small commits with clear messages, prefixed with the task id: `CC-2: add /api/v2/config`.
- Pull/rebase from `master` at the start of each task.

## 3. The API contract

- `api/openapi.yaml` is the single source of truth. Backend implements it exactly;
  the web app consumes it exactly. Generate types from it; do not hand-copy shapes.
- Not built yet → return schema-valid example data with `"stub": true`. The web app must
  show a visible "sample data" badge whenever `stub` is true.
- A change is needed → write it in `docs/v2/CONTRACT_CHANGES.md` and tell the human.

## 4. Honesty rules (the review depends on these)

1. **Real data only** for anything shown as real. Every document, case, order or statute
   stored in `data/` or `legal/` has: `source_url`, `retrieved_on` date, `sha256` of the
   saved file, and licence or terms note. AI-written text is never presented as a real
   document, case or statute.
2. **No invented legal citations.** Case names, statute sections, forums and deadlines shown
   to users come only from the knowledge base (`legal/`) or the case library (`data/cases/`).
   The LLM may phrase and explain; it may not supply a citation. A citation checker rejects
   any reference not found in our stores.
3. **No fake metrics.** Numbers in docs come from scripts that write to `reports/`.
4. If you cannot do something honestly, stop and say so in your STATUS file.

## 5. End of every task

1. Run the tests for your area and paste the summary.
2. Update your rows in `docs/v2/TASKS.md` and write `docs/v2/STATUS_<agent>.md`:
   what was built, files changed, how to run it, test results, open problems, what the
   human must do. Keep it under 60 lines.
3. Commit, then tell the human: "Task <id> done — please relay STATUS_<agent>.md to Claude."
