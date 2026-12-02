# STATUS — Claude Code

## CC-2 — API skeleton (done, merged)
- All 10 `/api/v2` endpoints exist. Real: `/analyze`, `/health`, `/config`, `/knowledge/clause-types`.
  Stubs (`"stub": true`, text starts `SAMPLE`): guidance, cases, chat, chat stream, draft.
- Every response is validated against `api/openapi.yaml` in tests. See `docs/v2/API_RUN.md`.
- Memory: 217.5 MB after start-up, 220.4 MB after one `/analyze` (`reports/v2_api_rss.json`, Windows;
  re-measure in the Linux image in AG-4).
- Open: the warm-up uses the deprecated `on_event`; `llm_mode: "api"` returns a failed summary until CC-6.

## CC-3 — real data collection (review)
- 11 official instruments in `legal/sources/` (all `current_version: unknown`) and 25 CCPA orders in
  `data/cases/` (26 requested; Flinto is an empty file on the portal). 23 of the 25 texts are OCR.
- Tools in `scripts/v2/` (polite downloader, ingest, inventory); counts in `reports/v2_data_inventory.json`.
- PDF originals are git-ignored (site terms unconfirmed); text, hashes and URLs are tracked.
- Blocked or portal-only sources (indiacode, meity, rbi, e-Jagriti, courts) are in `HUMAN_DOWNLOADS.md`.
- Grahak-Nyay not used: no licence, and no judgment corpus in its public repo.

## CC-3b — case review sheet (review)
- `docs/v2/CASE_REVIEW.csv`: 25 rows with in_scope, proposed tags, verbatim `operative_quote` and
  `penalty_quote`, notes, and your empty columns (`penalty_corrected`, `approve`, `reviewer_note`).
- `scripts/v2/apply_case_review.py`: dry run by default, `--apply` writes. yes → `verified`
  ("N. Rahul", `checked_by_team`); no → `withdrawn` + your note; blank → untouched. Steps: `CASE_REVIEW_HOWTO.md`.
- in_scope: 10 yes, 9 partial, 6 no. Check in the PDF: the 2025 Rapido text has no directions or amount;
  Ola's amount reads "710,00,000" beside "Rupees Ten Lakh only".

## CC-3c — dark-pattern tags (review)
- `legal/kg/v1/dark_patterns.yaml`: **13** specified dark patterns, counted from Annexure 1 of the
  Guidelines text. Name, definition and illustrations are verbatim (Gazette page headers removed);
  provenance has URL, date, sha256 and a verbatim quote; `verified: pending`.
- KG schema: new `DarkPattern` node and `RELATED_TO` edge (`status`, `rationale` required). 4 proposed
  links, all to `auto_renewal_trap`: subscription_trap, saas_billing, basket_sneaking, confirm_shaming.
- Case schema: new `dark_patterns`; a case can be approved with at least one clause type OR one dark pattern.
- Sheet: new `proposed_dark_patterns` column on 9 rows, each with a verbatim evidence quote in `notes`.
  Only patterns the order itself finds are tagged. 2 in-scope rows still have no tag (IndiGo, Namma Yatri).
- Tests: `pytest tests` → 163 passed; ruff clean.

## What the human must do
1. Merge `v2/backend` into master.
2. Review the sheet (`CASE_REVIEW_HOWTO.md`): dry run, then `--apply`. Confirm or reject the 4 proposed links.
3. Decide the two untagged in-scope rows (IndiGo, Namma Yatri), or answer no for now.
4. Do the manual downloads in `HUMAN_DOWNLOADS.md`; read the terms of use of consumeraffairs.gov.in
   and ccpa.doca.gov.in so the originals can be committed.
