# STATUS — Claude Code

## CC-2 — API skeleton (done, merged)
- All 10 `/api/v2` endpoints exist; responses are validated against `api/openapi.yaml` in tests
  (`docs/v2/API_RUN.md`). Memory 217.5 / 220.4 MB (`reports/v2_api_rss.json`, Windows).
- Open: the warm-up uses the deprecated `on_event`; `llm_mode: "api"` returns a failed summary until CC-6.

## CC-3 / CC-3b / CC-3c — real data, case sheet, dark patterns (done, merged)
- 11 official instruments and 25 CCPA orders with provenance (`reports/v2_data_inventory.json`);
  `CASE_REVIEW.csv` + `apply_case_review.py`; 13 dark patterns in `legal/kg/v1/dark_patterns.yaml`.
- No case is `verified` yet (your review is pending), so guidance returns no related cases.

## CC-4 — knowledge graph + real guidance (review)
- **Graph** `legal/kg/v1/` (VERSION 1.0.0), built by `scripts/v2/build_kg.py` only from texts in
  `legal/sources/`. From `reports/v2_kg_lint.json`: 79 nodes (35 provisions, 5 statutes, 4 forums,
  5 remedies, 1 deadline, 1 regulator, 13 dark patterns, 15 clause types) and 105 edges. 128 quoted items,
  all exact substrings of the extracted text, all `verified: pending`. Lint `ok: true`.
- Sources quoted: CPA 2019, E-Commerce Rules 2020 (the 2021 and 2026 amendments checked: they don't change
  4(3), 4(9) or 4(10)), Jurisdiction Rules 2021, Commission Rules 2020, Dark Patterns Guidelines 2023.
- **`/api/v2/findings/guidance` is real** (`stub: false`). `claim_value_inr` picks the level: general
  complaints up to ₹50 lakh District, then State to ₹2 crore, then National; unfair-contract complaints
  State to ₹10 crore, then National. Without an amount every level says "depends on the amount".
- 7 of the 8 priority clause types return quoted law; **`data_selling` returns `laws: []`** with
  "We haven't collected the law text for this yet". Dark-pattern guidelines appear only as
  `related_guidelines` labelled "related guideline — pending check".
- Fees are not shown (the 2020 table predates the 2021 limits; amendments not collected).
- Review: `docs/v2/KG_REVIEW.csv` (140 rows) + `scripts/v2/apply_kg_review.py` (dry run by default).
  Gaps: `docs/v2/KG_GAPS.md` (G1–G11, each mapped to a HUMAN_DOWNLOADS item). How to add a law:
  `docs/v2/KG_HOWTO_ADD.md`. 2 contract proposals added to `CONTRACT_CHANGES.md`.
- Tests: `pytest tests` → 360 passed (lint, quotes, contract, levels, gap note, cases, review flow).

## What the human must do
1. Merge `v2/backend`, and accept or reject the 2 CC-4 contract proposals.
2. Review `KG_REVIEW.csv` (dry run, then `--apply`) and `CASE_REVIEW.csv`, so laws and cases turn verified.
3. Download the `HUMAN_DOWNLOADS.md` §2 items (DPDP, Arbitration Act, Contract Act, RBI); then run CC-4b.
4. Read the 2026 E-Commerce amendment PDF for the sub-rule number and commencement date (KG_GAPS G10).
