# STATUS — Claude Code

## Task CC-3b — case review sheet (2026-12-03) · status: review

**Built**
- `docs/v2/CASE_REVIEW.csv`: one row for each of the 25 CCPA orders in `data/cases/`, with
  `in_scope`, `proposed_clause_types`, `operative_quote`, `penalty_quote`, `notes`, and empty
  `penalty_corrected`, `approve` and `reviewer_note` columns for you. (`reviewer_note` is one extra
  column, so a "no" can carry your reason.) Saved as UTF-8 with a BOM so Excel opens it.
- Every quote is copied from the raw `text.txt` with its original line breaks, OCR errors included.
  A test checks all 25 operative quotes and all 13 penalty quotes are exact substrings.
- `scripts/v2/build_case_review.py` builds the sheet (it refuses to overwrite once you have typed
  in it). `scripts/v2/apply_case_review.py` applies your decisions: dry run by default,
  `--apply` to write. `approve=yes` → `status: verified`, `verified_by: "N. Rahul"`,
  `verification: checked_by_team`, penalty = `penalty_corrected` if filled, else the OCR quote.
  `approve=no` → `status: withdrawn` + your note. Blank = untouched. Any bad row blocks everything.
- `data/cases/schema.json` gained `verification` and `withdrawn_reason`, and withdrawn cases no
  longer need an outcome or clause type. `docs/v2/CASE_REVIEW_HOWTO.md` explains the Excel steps.

**Triage result (counted from the CSV)**
- in_scope: **10 yes, 9 partial, 6 no**. The 6 "no" are misleading-ad or product-listing orders.
- **3 rows propose a clause type** (all `auto_renewal_trap`): PharmEasy (pre-added membership),
  McAfee (renewal screen with no cancel option) and Zepto (pre-ticked membership; flagged as a weak match).
- **7 in-scope rows have no matching clause type**: IndiGo seat prompts, BookMyShow and
  PhysicsWallah pre-ticked donations, SpiceJet pre-ticked consent, Namma Yatri, Ola and Rapido tip
  nudges. The script refuses `approve=yes` on them until a clause type exists.
- One file problem: the 2025 Rapido text ends at paragraph 54 with no directions or amount
  (see its note); check the PDF. Ola's amount reads "710,00,000" in OCR next to "Rupees Ten Lakh only".

**Tests:** `pytest tests` → **134 passed** (56 new, counting one per row: sheet fidelity, apply script on a temp copy:
dry run writes nothing, yes/no/blank, refusal without a clause type, Excel whitespace). ruff clean.
CC-3's STATUS replaces the CC-2 one in this file, so the old CC-2 "What the human must do" lines are gone.

**Open problems:** the keyword map in my notes is a proposal; originals are git-ignored; the two
site terms of use are still unread; the 25 originals are on this computer only.

**What you must do**
1. Review the sheet (`CASE_REVIEW_HOWTO.md`): dry run, then `--apply`.
2. Decide how dark patterns without a contract clause (pre-ticked add-ons, tip nudges, confirm
   shaming) should be represented: add clause types in CC-4, or leave those cases as `partial`.
3. Still pending from CC-3: the manual downloads in `HUMAN_DOWNLOADS.md`.
