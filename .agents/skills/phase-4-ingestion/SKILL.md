---
name: phase-4-ingestion
description: Phase 4 (Sprint 1) of UnTrap. Adds digital-PDF extraction with page provenance, local CPU OCR fallback for scanned pages and photos, and the /api/v1/scan/file endpoint. Use when the human types /phase-4-ingestion.
---

# Phase 4 — Sprint 1: Multimodal ingestion (digital PDF + local OCR)

**Goal:** users can drop in a PDF lease or a phone photo of a contract and get the same
verdict as pasted text, with the page number of every flagged clause. Proposal: §7 Sprint 1.

## Preconditions
`python gates/gate.py --phase 3` must be PASS / PASS_WITH_WARNINGS. The ML, RAG and
guardrail core is now **frozen**: do not change `ml_engine/` or thresholds in this phase.

## Tasks
1. `backend/app/ingestion/document_reader.py`
   - Digital PDF via PyMuPDF (`fitz`): text per page, paragraph boundaries kept, clause
     segmentation that records `source_page`.
   - A page is "scanned" if it has < 20 selectable characters; only those pages go to OCR.
   - Images (`.png .jpg .jpeg .webp`) always go to OCR.
   - OCR: Tesseract via `pytesseract` (`eng`; add `hin`/`tam` only if installed), with
     OpenCV grayscale → adaptive threshold → deskew. Fully local. Detect a missing
     Tesseract binary and return a clear error with install steps.
   - Limits: 20 MB, 50 pages, MIME sniffing (not just extension), encrypted PDFs rejected
     with a clear message.
2. `POST /api/v1/scan/file` (multipart): returns the `/scan` verdict plus `source_page`
   on each flagged clause and `latency_ms: {ocr_ms, ml_ms, rag_ms, total_ms}`. Clauses go
   through the same guardrails as text.
3. Fixtures in `tests/fixtures/ingestion/`: a multi-page digital lease PDF (generate it
   from text with known page placement), a scanned version of the same lease (render pages
   to images, add noise/skew), a checkout-trap screenshot PNG, a non-contract image, a
   corrupt PDF, an oversized file stub. Hand-typed ground truth `*.gt.txt` for OCR fixtures.
4. `scripts/eval/ocr_eval.py` → `reports/ocr_eval.json` per schema (route accuracy, page
   attribution, text-vs-PDF grade parity, malformed handling, CER clean/skewed, OCR p95).
5. Tests: `tests/test_ingestion.py` (≥ 6 unit tests) and 3 new E2E tests in
   `tests/test_untrap_e2e.py` — multi-page digital lease PDF, checkout-trap image via OCR,
   non-contract image refused by Stage 2. Total E2E: 12.

## Quality bar
Routing, page attribution, grade parity and malformed handling all 1.0 · CER ≤ 8% on clean
scans (≤ 15% skewed preferred) · no cloud OCR · 12/12 E2E.

## Gate
Run `python gates/gate.py --phase 4`. Walkthrough: gate table, latency breakdown, and an
OCR failure example if CER on skewed photos misses the SHOULD bar. Stop.
