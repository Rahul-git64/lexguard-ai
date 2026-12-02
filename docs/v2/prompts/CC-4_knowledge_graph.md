=== MODEL CHECK — do this before anything else ===
Required: Claude Opus 5.5 · Thinking: Medium
Reply with ONLY: "MODEL CHECK — I am running as <your model name>. Required: Claude Opus 5.5, Medium. Please confirm the model picker shows exactly this (yes/no)."
Then STOP until the human replies "yes". If you are not Claude Opus 5.5, reply "MODEL MISMATCH — please switch to Claude Opus 5.5 (Medium) and resend" and stop.
=== END MODEL CHECK ===

# Task CC-4 — knowledge graph + real `/findings/guidance`

Branch `v2/backend`, rebased on `master`. Read `docs/v2/AGENT_RULES_V2.md`, `docs/v2/DECISIONS.md`,
`docs/v2/DESIGN.md` (§1a, §1f), `legal/kg/schema.json`, `legal/sources/INDEX.csv`,
`legal/kg/v1/dark_patterns.yaml`, `data/cases/INDEX.csv`. Show a short plan first and wait for approval.

## Goal
Every guidance fact (law, provision, forum, how to file, deadline, fee, remedy) comes from a
KG node that quotes an official source we hold. Guidance is deterministic; no LLM in this task.

## 1. Build the KG (`legal/kg/v1/*.yaml`)
- Only from texts in `legal/sources/` (including anything the human added via `data/inbox/`
  after `ingest_manual`). Each Statute / Provision / Forum / Deadline / Remedy node and each
  legal edge carries `source_url`, `retrieved_on`, `sha256`, a verbatim `quote` (exact substring of
  the extracted text — test it), and `verified: pending`.
- Priority clause types (DECISIONS.md): auto_renewal_trap, price_increase_on_renewal,
  data_selling, forced_arbitration, one_sided_arbitrator, class_action_waiver, no_refunds,
  unilateral_change. For each, add the `MAY_ENGAGE` edges you can support with a quote.
- If the instrument a clause type needs is not in `legal/sources/` yet (e.g. DPDP Act,
  Arbitration Act, Contract Act, RBI e-mandate framework), do NOT fill it from memory: leave the
  clause type with no law edges and list it in `docs/v2/KG_GAPS.md` (what is missing, which file
  in HUMAN_DOWNLOADS.md would fill it).
- Forums and filing: Consumer Commission levels and pecuniary limits from the Jurisdiction Rules
  2021 text; limitation period and other procedure from the CPA 2019 / Commission rules text;
  e-Daakhil / e-Jagriti / National Consumer Helpline only if a collected official page quotes it.
- `steps`, `if_signed` and `negotiation_tips` templates per clause type in `clause_types.yaml`:
  plain-English, practical, no legal fact inside a template unless it references a node id.
- Link verified cases: `related_case_ids` = verified cases with that clause type or a RELATED_TO
  dark pattern (collected-but-unverified cases are never returned).

## 2. Loader and validation
- `backend/app/kg/load.py`: in-memory graph, fail-fast checks (DESIGN §1a), `legal/kg/VERSION`.
- `scripts/v2/kg_lint.py`: schema + quote-substring + dangling-edge checks → `reports/v2_kg_lint.json`.

## 3. `/api/v2/findings/guidance` (real)
- Per DESIGN §1f. `claim_value_inr` selects the Commission level from the Jurisdiction Rules node;
  without it, show the levels with "depends on the amount". `signed` switches `if_signed`.
- `state` filters `conditions.state` edges. Unknown → national guidance only.
- Every `LawRef.verified` = the node's `verified` value. `stub: false`.
- A clause type with no law edges returns guidance with `laws: []`, general consumer steps, and a
  plain note "We haven't collected the law text for this yet" — never filler.

## 4. Human review sheet
`docs/v2/KG_REVIEW.csv`: one row per node/edge with its quote, source_url and a blank `approve`
column; `scripts/v2/apply_kg_review.py` sets `verified: checked_by_team` / `verified_by: "N. Rahul"`
on approved rows (dry run by default), same pattern as the case review.

## Tests
KG lint passes; every quote is a substring; guidance validates against `api/openapi.yaml`; each
priority clause type returns guidance (or the honest gap note); claim_value_inr picks the right
level on 3 amounts taken from the Rules text; no unverified case appears in related_case_ids.

Finish: update STATUS and TASKS (CC-4 → review), commit `CC-4: knowledge graph + guidance`, say
"Task CC-4 done — please relay STATUS_claude_code.md and KG_GAPS.md to Claude." and stop.
