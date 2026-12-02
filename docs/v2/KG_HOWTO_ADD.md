# How to add a new law to the knowledge graph (for CC-4b and later)

Use this when a new official text arrives, for example the DPDP Act or the Arbitration Act
(see `KG_GAPS.md`). Nothing is written from memory: every fact in the graph quotes a text we hold.

## 1. Ingest the file (human, then agent)
1. Save the official PDF in `data\inbox\` and add a manifest row (`docs/v2/HUMAN_DOWNLOADS.md` §0):
   `kind` = `statute`, `notes` = `instrument=<full title>|current_version=<yes|no|unknown>`.
2. `python -m scripts.v2.ingest_manual --dry-run`, then without `--dry-run`. The file lands in
   `legal/sources/`, its text in `legal/sources/text/<file stem>/text.txt`, and a row in `legal/sources/INDEX.csv`
   with `source_url`, `retrieved_on` and `sha256`.

## 2. Read the extracted text (agent)
3. Open `text.txt`. Check the extraction (OCR or text layer in `extraction.json`), and find each section you
   need. Note the Gazette page headers: a quote must not cross one.
4. Check amendments you hold for the same instrument. Quote the wording as amended where an amendment text
   covers it, and say in the node's `notes` which instrument the quote came from. If you cannot tell which
   version is in force, say so in `notes`. Never guess.

## 3. Add nodes in `scripts/v2/build_kg.py` (agent)
5. Add the file to `SRC` (short key → file name in INDEX.csv).
6. Add one entry to `STATUTES` (quote the short-title sentence) and one `PROVISIONS` entry per section you
   need: `id` (e.g. `DPDP-2023-S6-1`), `statute_id`, `ref` as printed, `title`, a one-sentence
   `plain_english` that adds no new facts, `q=(start phrase, end phrase)` copied from the text, and `notes`.
7. Add `FORUMS`, `DEADLINES` or `REMEDIES` only if the text states them (with their own quotes).

## 4. Link it (agent)
8. In `edge_specs()` add `ENFORCED_IN` edges from the new provisions to the forum the text names (with a
   `value_limit` if the forum depends on the claim value), and `MAY_ENGAGE` edges from each clause type the
   text clearly covers, each with a one-line `rationale` that says "depends on the facts" where it does.
9. If a template in `legal/kg/v1/clause_types.yaml` should mention the new law, refer to it only as
   `[NODE-ID]`. Remove the gap's wording from templates and notes if it no longer applies.

## 5. Build, lint, test (agent)
10. `python -m scripts.v2.build_kg` (fails if a phrase is missing or a quote crosses a page header;
    earlier review decisions are kept for unchanged quotes).
11. `python -m scripts.v2.kg_lint` must print `"ok": true` (schema, exact quotes, no dangling edges).
12. `pytest tests/kg_v2 tests/api_v2` must pass. Add a test that the clause type now returns the new law.

## 6. Review rows (human)
13. Rebuild the sheet with `python -m scripts.v2.build_kg_review`. It refuses to overwrite once you have typed
    in it: apply your earlier decisions first.
14. Review the new rows in `docs/v2/KG_REVIEW.csv`, then run `python -m scripts.v2.apply_kg_review`
    (dry run) and add `--apply`.
15. Update `KG_GAPS.md` (mark the gap closed) and commit `CC-4b: add <instrument>`.
