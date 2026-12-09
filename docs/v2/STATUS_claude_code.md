# STATUS — Claude Code

## Earlier tasks
- CC-2 merged: all `/api/v2` endpoints, contract-validated. CC-3: 11 instruments + 25 CCPA orders.
- CC-4 merged: knowledge graph + real `/findings/guidance`. CC-5 merged: real `/cases/*` (verified cases
  only) + citation checker. Open from CC-5: the deployed API needs `model_int8.onnx` (AG-4).

## CC-7 — drafter (review)
**What it is:** `POST /api/v2/draft` is real for 3 types. It is deterministic, with no LLM. Method:
requirements spec → fact form → template + KG quotes → CC-5 citation check. One page for the dean:
`docs/v2/DRAFTER.md`.
- Specs `legal/drafter/v1/`: `grievance_officer_complaint` (proposed enum value), `legal_notice`,
  `consumer_complaint` (file `consumer_commission_complaint.yaml`). Each has required/optional fields with
  questions and placeholders, ordered sections, and the node types each section `may_cite`.
- Missing facts → `missing_fields` questions and no draft; `allow_blanks=true` → visible `[PLACEHOLDERS]`.
- Every legal sentence quotes a KG node and is checked; failing sentences are dropped and counted
  (`metadata.sentences_dropped`, 0 for all goldens). `verified: pending` law → `metadata.pending_check`.
- The Commission comes from `guidance.select_forums` (moved out of `build_guidance`, shared, not copied).
  Unfair-contract grounds use the Act's State (to ₹10 crore) / National limits, with a warning.
- `data_selling`: no law stated, plus a warning. `signed=true`: the "signing does not waive your rights"
  paragraph is **left out**, because no KG quote supports it; it is recorded as KG_GAPS **G12** (Contract Act).
- `POST /api/v2/draft/docx` (python-docx 1.2.0, pinned with lxml in `requirements.txt`); 422 if details are
  missing, 501 only if the import fails.
- Privacy: personal fields are never logged or put in warnings; 422 errors on `/api/v2/draft*` show only
  the field and the problem, never the value. Golden inputs are fictional (SAMPLE USER, Example Platform
  Pvt Ltd, SAMPLE-ORDER-001).
- `rewrite_facts()` is the only CC-6 hook: it may change the facts paragraph, never the law.
**KG additions** (quoted from `legal/sources/`, all `pending`): E-Commerce Rules 4(4) and 4(5), plus the
2026 amended 4(5) wording (in force unknown, G10); Procedure Regulations 2020 reg. 7(1) and 7(4); forum
`platform-grievance-officer`; deadlines 48 h and one month. Lint ok: 88 nodes, 115 edges, 140 quoted items.
`KG_REVIEW.csv` rebuilt (152 rows; it had no decisions). Case review files were not touched.
**Tests:** `pytest tests --ignore=tests/e2e` → **487 passed** (36 in `tests/drafter_v2`: 3 goldens, missing
fields, blanks, grounding / may_cite, dropped-sentence path, determinism, contract shape, Commission level,
privacy, stubs, docx 200/422/501).
**Contract proposals (5):** `grievance_officer_complaint` enum value; `DraftRequest` additions;
`DraftResponse` additions (`sections`, `warnings`, `missing_fields`, `metadata`); `POST /draft/docx`;
`Config.draft_type_status`.

## For Antigravity
- `/config` → `draft_type_status`: `negotiation_email` and `fair_clause` are `stub`. Hide them, or show the
  sample badge. Their `/draft` responses have `stub: true` and `metadata.status: "stub"`.
- `/draft` with missing details returns `missing_fields[{field, question}]` and an empty body: show the
  questions. Show `warnings[]` and the "pending check" items next to the draft.

## Open problems
- The consumer complaint follows the texts we hold, not the official e-Daakhil form (G8). The verification
  or affidavit format is missing. Only clause (a) of CPA s.34(2) is quoted, so the place of filing is
  left for the user to check.
- Fees are still not shown (Commission Rules amendments not collected, G9).

## What the human must do
1. Merge `v2/backend`; decide the 5 CC-7 proposals (and the 4 earlier ones still open).
2. Review `KG_REVIEW.csv` (new rows for the grievance officer and the procedure regulations).
3. Download the Contract Act (HUMAN_DOWNLOADS §2 item 4) so G12 can be decided in CC-4b.
