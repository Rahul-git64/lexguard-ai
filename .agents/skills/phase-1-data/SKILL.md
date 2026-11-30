---
name: phase-1-data
description: Phase 1 of UnTrap. Builds the unified, deduplicated multi-label dataset (OPP-115, Princeton dark patterns, custom Indian corpus with hard negatives) and leakage-free 80/10/10 splits. Use when the human types /phase-1-data.
---

# Phase 1 — Dataset construction & leakage prevention

**Goal:** a clean, documented dataset whose splits cannot leak, with enough hard negatives
to teach the model negation. Proposal reference: §5.1.

## Preconditions
Run `python gates/gate.py --phase 0`. If it is not PASS / PASS_WITH_WARNINGS, stop and say so.

## Tasks
1. `data_pipeline/schema.py`: a pydantic model per row:
   `id, text, source (opp115|princeton|custom_indian), labels (dict of the 4 labels → 0/1),
   is_hard_negative (bool), is_negated_safe (bool), category_hint, sha256`.
2. `data_pipeline/fetch_and_verify.py`: download/load real, citable corpora into
   `data/raw/`, verify checksums, and map annotations to the four labels. Use as many of
   these as are obtainable; each one fills a specific gap:

   | Corpus | Gives us | Where to look |
   |---|---|---|
   | OPP-115 (and APP-350 if obtainable) | `data_selling` + neutral privacy prose | usableprivacy.org |
   | CLAUDETTE unfair ToS (LexGLUE `unfair_tos`) | `forced_arbitration` + unfair-clause negatives | Hugging Face `coastalcph/lex_glue` |
   | ToS;DR points | crowd-labelled "sells your data", "auto-renews", "arbitration" | tosdr.org data/API |
   | Princeton dark patterns (Mathur et al. 2019) | subscription traps, sneaking | github.com/aruneshmathur/dark-patterns |
   | CUAD | renewal terms, liquidated damages / forfeiture | Hugging Face / atticusprojectai.org |
   | Custom Indian corpus (task 3) | UPI AutoPay/NACH, TNRRRLT deposits, ACA §12(5) | written for this project |

   Check each source's actual licence and record it. If a corpus needs a licence click,
   a login or a form, stop and ask the human; never scrape around it. Write every mapping
   rule in `docs/DATA_CARD.md` (e.g. which OPP-115 practice/attribute values become
   `data_selling`, which CLAUDETTE category becomes `forced_arbitration`) and keep a
   `mapping_confidence` per source. Rows whose mapping is ambiguous are dropped, not guessed.
3. Custom Indian corpus `data/custom/indian_clauses.jsonl`: UPI AutoPay/NACH traps,
   TNRRRLT deposit forfeitures, ACA §12(5) unilateral arbitration, deposit/painting levies,
   and ≥ 200 hard negatives — consumer-friendly clauses that reuse trigger words
   (`INR`, `cancel`, `trial`, `arbitration`, `deposit`, `third party`, `UPI AutoPay`) with
   negation. Write them with real variety in vendor names, amounts, Indian legal phrasing
   and lease formats (Chennai, Bengaluru, Delhi). Flag in the data card that they were
   authored for this project. Give each row a `template_family` id and split Indian rows
   **by family** (group split), so test phrasings never appear in training; otherwise
   the Indian test scores only measure template memorisation.
4. `data_pipeline/build_splits.py`: normalise text, SHA-256 on normalised text, drop exact
   duplicates **before** splitting, then iterative stratified 80/10/10 split on the label
   vector (seed 42). Also check near-duplicates (lowercase, collapse whitespace, strip
   punctuation) across splits and move collisions into the same split.
5. Label-noise handling: create `data/relabel_log.csv` (`id, old_labels, new_labels,
   reason, reviewer`). Known case from the proposal: `opp_115_5e68fa1a1a82` ("share your
   personal information with third parties who purchase leads") is predatory data selling
   mislabeled as safe — relabel it here, in the data, rather than explaining it away later.
6. `scripts/eval/data_report.py` writing `reports/data_report.json` exactly as in
   `gates/REPORT_SCHEMAS.md`.
7. `data/SOURCES.md`: each corpus, URL, version/commit, licence, citation.
8. `tests/test_data_pipeline.py` (≥ 4 tests): schema validation, no cross-split hash
   overlap, deterministic split with seed 42, negation hard negatives present in val and test.

9. Export `data/processed/` as one zip with SHA-256s in `data/processed/MANIFEST.json`,
   ready to upload to Google Drive for the Colab notebooks in Phase 2.

## Quality bar (what the gate checks)
≥ 4,500 rows · 0 schema violations · 0 cross-split exact dupes · train ratio 0.78–0.82 ·
≥ 200 hard negatives (≥ 14 in val) · ≥ 8 test positives per label (≥ 20 preferred).

If a label has fewer than 20 test positives, say so in the Walkthrough: with 9 positives
one error moves F1 by ~0.05, so later metrics for that label are noisy.

## Do not
- Do not train any model.
- Do not look at test-split rows when designing the custom corpus.

## Gate
Run `python gates/gate.py --phase 1`. Walkthrough: gate table, label counts per split,
data-card summary, and the manual items for the human in `gates/signoffs/phase-1.yaml`
(label audit of 50 rows, licence check). Stop. Do not start Phase 2.
