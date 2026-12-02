=== MODEL CHECK — do this before anything else ===
Required: Claude Sonnet 5.5 · Thinking: Medium
Reply with ONLY: "MODEL CHECK — I am running as <your model name>. Required: Claude Sonnet 5.5, Medium. Please confirm the model picker shows exactly this (yes/no)."
Then STOP until the human replies "yes". If you are not Claude Sonnet 5.5, reply "MODEL MISMATCH — please switch to Claude Sonnet 5.5 (Medium) and resend" and stop.
=== END MODEL CHECK ===

# Task CC-3 — collect real data with provenance

Branch `v2/backend` (rebase on `master` first). Read `docs/v2/AGENT_RULES_V2.md`,
`docs/v2/DECISIONS.md`, `docs/v2/DESIGN.md` (§1a, §1b), `docs/v2/SOURCES_V2.md`,
`data/cases/schema.json`, `legal/kg/schema.json`.

Goal: real, traceable source material for the knowledge graph (CC-4) and the case library
(CC-5). Priority clause types (DECISIONS.md): auto_renewal_trap, price_increase_on_renewal,
data_selling, forced_arbitration, one_sided_arbitrator, class_action_waiver, no_refunds,
unilateral_change.

## 1. Tools first
- `scripts/v2/fetch_official.py`: polite downloader (≤ 1 request/s, generic UA, records
  `source_url`, `retrieved_on`, `sha256`, HTTP status, final URL). Reads the site's terms /
  `robots.txt` once and refuses hosts you have listed as manual-only.
- `scripts/v2/extract_case_text.py`: original → `text.txt` + `extraction.json` (PyMuPDF; OCR
  only if no text layer, and record that).
- `scripts/v2/ingest_manual.py`: ingests files the human drops in `data/inbox/` using
  `data/inbox/manifest.csv` (`filename, source_url, retrieved_on, kind, notes`) into
  `legal/sources/`, `data/cases/<case_id>/` or git-ignored `data/raw/terms/`.
- `scripts/v2/data_inventory.py` → `reports/v2_data_inventory.json` (counts by kind, status,
  clause type, missing fields). All numbers you report come from this file.

## 2. Statutes and instruments (SOURCES_V2 §C, priority C1, C2, C3, C4, C5, C7, C8, C9, C10, C13)
Download official copies where allowed into `legal/sources/` (large Gazette PDFs git-ignored,
hash tracked). Extract text. Do **not** create KG nodes yet (CC-4) — but write
`legal/sources/INDEX.csv` listing each instrument with url, date, sha256, and whether it is
the current consolidated version (say "unknown" if you can't tell).

## 3. Cases and orders (SOURCES_V2 §B)
Start with official copies of these leads (they are reported in the press; confirm each on
the official host, otherwise record as "not found"):
- CCPA order against PharmEasy (Axelia Solutions), reported Nov 2025 — auto-added paid
  subscription / "basket sneaking"; T&Cs allowing auto-renewal on prior consent held unfair.
- CCPA orders against PhysicsWallah and McAfee (2026, dark patterns incl. renewal
  "confirm-shaming"); Zepto; SpiceJet; InterGlobe Aviation (IndiGo) — reported in 2026 commentary.
- CCI Google Play billing orders and the NCLAT appeal; WhatsApp 2021 privacy-policy order
  (CCI) and NCLAT judgment of Nov 2025.
- Supreme Court leads in SOURCES_V2 §B5.
For each found item: `data/cases/<case_id>/` with original, `text.txt`, `extraction.json`,
`meta.json` (`status: collected`). `outcome` and `penalty` only with a verbatim
`outcome_quote` from the document. No LLM-written summary unless marked
`summary_author: "llm_draft_reviewed"` — and leave `summary` empty for now. Update
`data/cases/INDEX.csv`.

## 4. Human download checklist
Write `docs/v2/HUMAN_DOWNLOADS.md`: numbered, click-by-click, for a non-technical person:
- §A company terms (17 services): exact page to open, "Save as PDF" steps, file name to use,
  manifest.csv row to add.
- §B4/B6 e-Jagriti / CONFONET / High Court searches: for each priority clause type, 2–3
  exact search phrases, which results to pick (consumer vs online service, judgment not
  interim order), file naming, manifest rows. Aim for 20–25 judgments total.
Keep it to what a person can finish in about 2 hours.

## 5. Grahak-Nyay
Check the repo licence and what was actually released (the ACL/arXiv paper describes a corpus of
570 consumer-court judgments as well as QA sets — confirm which parts are public). Record the
finding in SOURCES_V2 §B7. Use only if the licence allows; never show synthetic items as real.

## Rules
- Real data only; every item has source_url, retrieved_on, sha256, licence_note.
- No scraping of interactive search portals or sites whose terms forbid automation.
- Don't touch `web/`, `deploy/`, `api/`, `gates/`.
- Tests: schema validation of every `meta.json`; every `outcome_quote` and key passage is a
  substring of `text.txt`; inventory script runs.

Finish: paste the inventory summary, update `docs/v2/STATUS_claude_code.md` and the CC-3 row
(→ review), commit `CC-3: real data collection`, say
"Task CC-3 done — please relay STATUS_claude_code.md and HUMAN_DOWNLOADS.md to Claude." and stop.
