# STATUS — Claude Code

## Earlier tasks (CC-2 merged; CC-3, CC-4 review)
- CC-2: all `/api/v2` endpoints, contract-validated. CC-3: 11 instruments + 25 CCPA orders with provenance.
- CC-4: KG v1.0.0 (79 nodes, 105 edges, 128 quoted items, all `pending`); `/findings/guidance` real.
  Details: `KG_GAPS.md`, `KG_REVIEW.csv`, `CASE_REVIEW.csv`.

## CC-5 — case search + citation checker (review)
**Index** (`scripts/v2/build_case_index.py` → `artifacts/case_index/`): 25 cases, 849 chunks (120–220 words,
30-word overlap, never ending inside an open quote). Page numbers and repeated header lines are skipped
for chunk text (`stripped.json`). Offsets point into the untouched `text.txt`. The MANIFEST has the sha256
of each text and original, plus status, chunk count, model, licence and τ. BM25 + 1.7 MB of vectors.
- Encoder: `BAAI/bge-small-en-v1.5`, licence **MIT** (model card `license: mit`; README: free for
  commercial use). Exported once by `scripts/v2/export_case_encoder.py`. The fp32 ONNX matches
  sentence-transformers exactly (cos 1.000). The **API embeds queries with the INT8 file** (per-channel
  QUInt8, 32 MB, parity 0.997). Chunk vectors are built offline with sentence-transformers.
- **Memory** (`reports/v2_api_rss.json`, Windows): 349 MB with the case index loaded (was 218 before
  CC-5; fp32 would be 441). `torch_loaded_in_api_process: false`. Warm search about 36 ms. Build process: 779 MB (offline).
**Search** — `/cases/search` and `/cases/{id}` are real (`stub: false`):
- Query: KG `search_terms` + quote (first 300 characters) + linked provision titles + names of
  RELATED_TO dark patterns. RRF over BM25 and dense, with a boost for cases linked by clause type or
  dark pattern. Results are grouped by case and `relevance` is cosine. The DESIGN 1c threshold applies.
  Results are never padded; the note is "No close matches in our library for this clause."
- **Only `verified` cases are returned. None is verified yet, so users get `[]` until you review
  CASE_REVIEW.csv.** After that, restart the API; no rebuild is needed (statuses are read live).
- `LEXGUARD_INCLUDE_UNVERIFIED=1` (local only, off by default, not in any deploy config) adds collected
  and draft cases with "[UNVERIFIED] " before the title. Guidance ignores it.
- `related_case_ids` in guidance uses the same search (verified only). `/health` gains `case_dense`.
- `LEXGUARD_CASE_DENSE=0` forces BM25-only. A missing or broken encoder falls back to BM25-only by itself.
**Relevance** (`tests/cases_v2/relevance_set.yaml`, `reports/v2_case_retrieval.json`): 12 demo-doc
findings. Relevance was judged by me from the case texts (please review). There are 8 queries with
relevant cases and 4 with none (arbitration, class action, penalty fee). Hybrid recall@5 is **0.66** and
no negative query returns a case. BM25-only scores 0.38 / 0. τ_dense = **0.70**, tuned only on this set
(rough: 12 queries; re-tune in CC-8). Weakest: data_selling (0); the library has no data-sharing order.
**Citation checker** `backend/app/v2/citations.py` (pure; for CC-6/CC-7): markers against a per-request
allow-list; free-text statutes / sections / rules / case names / reporters / forums resolved against
KG + case aliases; quotes must be verbatim (whitespace and quote marks normalised, "..." allowed);
₹ amounts and periods must appear in allowed sources. A case text supports numbers only if the case is cited.
`drop_failing_sentences`, and `failure_counts` (log counts only). 62 tests cover good, bad and tricky
answers: a real section not allowed, the right number under the wrong statute, a 1986 vs 2019 Act,
invented cases and reporters, altered or reordered quotes, invented amounts and days.
**Run:** `python scripts/v2/export_case_encoder.py` (once; needs torch + `onnx`),
`python scripts/v2/build_case_index.py`, `python scripts/v2/eval_case_retrieval.py [--tune]`,
`python scripts/v2_measure_rss.py`.
**Tests:** `pytest tests --ignore=tests/e2e` → 438 passed.
**Files:** new `backend/app/v2/{case_index,case_search,citations}.py`, 3 scripts in `scripts/v2/`,
`tests/cases_v2/`, `artifacts/case_index/` (small files tracked; `*.onnx` git-ignored). Changed:
`api/v2/router.py` (API_VERSION now draft.3), `tests/api_v2/test_contract.py`, `scripts/v2_measure_rss.py`,
`.gitignore`, `requirements.txt` (+tokenizers), `requirements-dev.txt` (+onnx). 2 contract proposals.

## Open problems
- The deployed API needs `artifacts/case_index/encoder/model_int8.onnx` (32 MB, git-ignored). AG-4 must
  run the export script in the image build or ship the file. Without it, search runs BM25-only (recall 0.38).
- The chunker treats a line repeated 3+ times as a header. It also drops repeated screenshot OCR lines
  (for example "Order Summary") from chunk text; the offsets are unaffected.
- The citation checker is regex-based. It cannot tell which source a quote is attributed to (any allowed
  source counts), and lower-case generic forum words ("consumer court") are not checked.

## What the human must do
1. Merge `v2/backend`; accept or reject the 4 open contract proposals (2 from CC-4, 2 from CC-5).
2. Review `CASE_REVIEW.csv` so cases become `verified`; until then case search returns nothing to users.
3. Check my relevance judgements in `tests/cases_v2/relevance_set.yaml`.
4. Tell AG-4 about the ONNX file (open problem 1). Keep `LEXGUARD_INCLUDE_UNVERIFIED` out of deploy config.
