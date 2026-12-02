# STATUS — Claude Code

## Task CC-3 — real data collection (2026-12-02/03) · status: review

**Tools** (`scripts/v2/`): `fetch_official.py` (1 request/s, robots.txt, stops on 401/403/418/429,
manual-only host list, tracked log `data/catalogs/fetch_log.jsonl`), `collect_official.py`
(CCPA catalog / orders / instruments), `extract_case_text.py` (PyMuPDF, OCR only without a text
layer), `ingest_manual.py` (files the human puts in `data/inbox/`), `build_case_meta.py`,
`data_inventory.py` → `reports/v2_data_inventory.json`. Every figure below comes from that file.

**Collected (official hosts only, all with source_url, retrieved_on, sha256)**
- **11 instruments** in `legal/sources/` (+ `INDEX.csv`, text in `legal/sources/text/`): Consumer
  Protection Act 2019 (+ corrigendum, coming-into-force notification), E-Commerce Rules 2020
  (+ corrigendum, 2021 and 2026 amendments), Dark Patterns Guidelines 2023, Jurisdiction Rules 2021,
  Consumer Commission Rules 2020, Commission Procedure Regulations 2020. `current_version` is
  `unknown` for all 11.
- **CCPA catalog:** 238 orders listed (`data/catalogs/ccpa_orders_catalog.json`).
- **26 CCPA orders requested; 25 stored** (Flinto Learning is a 0-byte file on the official site).
  Folders: `data/cases/<id>/` with text.txt and extraction.json. **2 have `meta.json` (status
  `collected`)**: PharmEasy/Axelia and McAfee. **23 are drafts** (`meta.draft.json` lists candidate
  clause types and operative sentences) because I would not guess: no "directed to pay a penalty"
  sentence or no strong clause pattern. Inventory: 25 folders = 23 draft + 2 collected.
- 23 of the 25 texts came from OCR (scanned orders); 2 have a text layer. OCR errors exist (the rupee sign is read as
  "=" or "€"; one McAfee case number read "YY-…", so `case_number` is null there).
- **Grahak-Nyay:** no licence (API `license: null`, `/license` 404), only Q&A/chat data, no
  judgment corpus found → **not used** (SOURCES_V2 §B7).
- **Honest gap:** the target of 20 *collected* cases by 6 Dec is **not met** in the strict sense:
  2 classified, 23 awaiting a reviewer. The 8 priority clause types match dark-pattern orders
  weakly; most CCPA orders are about misleading ads or service charges.

**Not fetched, because blocked or manual by policy:** indiacode (403), meity (403), rbi (418),
egazette, e-Jagriti, CONFONET, NCDRC, court sites. See `docs/v2/HUMAN_DOWNLOADS.md` (judgments,
7 statute items, 17 company terms; about 2 hours).

**Git:** PDF originals are git-ignored (site terms unconfirmed; ~72 MB); text, hashes and URLs are
tracked, so a clone can re-download and verify. `data/inbox/` is git-ignored.

**Tests:** `pytest tests` → **78 passed** (34 new in `tests/data_v2`: meta schema, quote ⊂ text.txt,
sha256, index vs files, inventory, fetch policy refuses manual-only hosts, notes parser). ruff clean.

**Open problems:** terms-of-use of consumeraffairs.gov.in and ccpa.doca.gov.in not read by a human;
`current_version` unknown; clause types on the 2 metas are keyword-based (need review).

**What the human must do**
1. Do `HUMAN_DOWNLOADS.md` (start with the judgments), then run its section 4 commands.
2. Read the two sites' terms of use, then tell Claude; originals can then be committed.
3. Name the reviewer for the 23 draft cases (CC-4/CC-5 or you), and for `verified` status.
