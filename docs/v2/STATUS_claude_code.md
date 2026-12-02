# STATUS — Claude Code

## Current: CC-3b — case review sheet (2026-12-03) · status: review

- `docs/v2/CASE_REVIEW.csv`: one row for each of the 25 CCPA orders in `data/cases/`: `in_scope`,
  `proposed_clause_types`, `operative_quote`, `penalty_quote`, `notes`, plus your empty columns
  `penalty_corrected`, `approve` and `reviewer_note` (an extra column so a "no" can carry a reason).
  UTF-8 with a BOM, so Excel opens it correctly.
- Every quote is copied from the raw `text.txt`, OCR errors included. A test checks all 25 operative
  quotes and all 13 penalty quotes are exact substrings.
- `scripts/v2/build_case_review.py` builds the sheet (it will not overwrite once you have typed in it).
  `scripts/v2/apply_case_review.py` applies your decisions: dry run by default, `--apply` to write.
  `yes` → `verified` (`verified_by` "N. Rahul", `verification` checked_by_team, penalty =
  `penalty_corrected` if filled, else the OCR quote). `no` → `withdrawn` + your note. Blank = untouched.
  One bad row blocks all writes.
- `data/cases/schema.json` gained `verification` and `withdrawn_reason`; withdrawn cases need no
  outcome or clause type. `docs/v2/CASE_REVIEW_HOWTO.md` has the Excel steps.

**Triage (counted from the CSV):** in_scope 10 yes, 9 partial, 6 no (misleading-ad or product-listing orders).
- 3 rows propose a clause type, all `auto_renewal_trap`: PharmEasy, McAfee, Zepto (Zepto is a weak match).
- 7 in-scope rows have no matching clause type: IndiGo, BookMyShow, PhysicsWallah, SpiceJet,
  Namma Yatri, Ola, Rapido 2026. `approve=yes` is refused on them until a clause type exists.
- File problems: the 2025 Rapido text ends at paragraph 54 with no directions or amount; Ola's amount
  reads "710,00,000" in OCR beside "Rupees Ten Lakh only". Check both in the PDF.

**Tests:** `pytest tests` → **134 passed**. ruff clean.

## Earlier tasks (details in git history)
- **CC-2, API skeleton (done, merged).** All 10 `/api/v2` endpoints exist: `/analyze`, `/health`,
  `/config`, `/knowledge/clause-types` are real; guidance, cases, chat, chat stream and draft are
  stubs (`"stub": true`, text starts `SAMPLE`). Tests validate every response against
  `api/openapi.yaml`. Memory: **217.5 MB** after start-up, **220.4 MB** after one `/analyze`
  (`reports/v2_api_rss.json`, Windows; re-measure in the Linux image in AG-4).
- **CC-3, real data collection (review).** From `reports/v2_data_inventory.json`: 11 official
  instruments (`current_version` unknown), 25 CCPA orders stored of 26 requested (Flinto is an empty
  file on the portal), 2 with `meta.json`, 23 drafts. PDF originals are git-ignored; text, hashes and
  URLs are tracked. Blocked or portal-only sources are listed in `docs/v2/HUMAN_DOWNLOADS.md`.

## Open problems
- The FastAPI warm-up uses `on_event`, which is deprecated (a warning only).
- `llm_mode: "api"` returns `summary.status: "failed"` until CC-6.
- v1 model weaknesses in `docs/DEMO_SPECTRUM.md` still apply (e.g. Roblox "data selling").
- Clause types and notes in the sheet are my proposals; originals exist only on this computer;
  the terms of use of consumeraffairs.gov.in and ccpa.doca.gov.in are still unread.

## What you must do
1. Merge `v2/backend` into master.
2. Review the sheet (`CASE_REVIEW_HOWTO.md`): dry run, then `--apply`.
3. Decide how dark patterns without a contract clause (pre-ticked add-ons, tip nudges, confirm
   shaming) are represented: new clause types in CC-4, or leave those cases as `partial`.
4. Do the manual downloads in `HUMAN_DOWNLOADS.md`; read the two sites' terms of use.
