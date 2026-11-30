# UnTrap — handoff / resume point (saved 2026-12-01 01:10 IST)

Read this first when resuming. Then read AGENTS.md and gates/PROGRESS.md.

## Where things stand
| Phase | Status |
|---|---|
| 0 Foundation | PASS |
| 1 Data | PASS (tag phase-1-pass). 5,347 rows. All 128 CUAD rows excluded after audit (data/audit/AUDIT_NOTES.md) |
| 1b Hard test sets | Challenge suite DONE and frozen (tag testsets-frozen = 5bc00f6, 658 items, 14 categories). Real-world probe NOT started. Gate 1b not passed (probe + sign-offs missing) |
| 2 Model | Track A (LightGBM + TreeSHAP) trained: test macro F1 0.6984, challenge macro F1 0.5967, contrast pairs 0.3125, invariance 0.4688. Track B transformer: Colab notebook running (T4). Ensemble code ready. Gate 2 not run |
| 3 Legal + guardrails | DEMO VERSION ONLY (not gated): backend/app/legal.py, guardrails/core.py, main.py /api/v1/scan, static/index.html |
| 4-7 | Not started |

## Demo
- Start: `.venv\Scripts\Activate.ps1` then `python -m uvicorn backend.app.main:app --port 8000` → http://127.0.0.1:8000
- Known behaviour: keyword-driven false alarms (fair AutoPay, fair deposit, "arbitration is optional"). Do NOT tune to demo samples.
- Live demo order: BNPL doc → "never sell… except" → Hinglish → compliant renewal (false alarm) → injection + recipe → numbers (docs/REVIEW_STATUS.md). Long doc: the Chennai lease in the chat log.

## When the Colab export arrives
1. Extract transformer_export.zip into artifacts\transformer\ (MANIFEST.json, model_int8.onnx, tokenizer, thresholds.json).
2. Copy transformer_run_card.json into notebooks\.
3. `python -m ml_engine.ensemble` (val-only choice) → restart server.
4. `python scripts/eval/eval_transformer.py` and `python scripts/eval/eval_challenge.py` once each; update docs/REVIEW_STATUS.md.

## Next after the review (in order)
1. Phase 1b: collect the real-world probe (≥80 clauses, ≥20 public Indian sources, systematic sampling), human-verify labels, sign off, pass gate 1b.
2. Phase 2: finish Track B + ensemble, write MODEL_CARD, pass gate 2.
3. Phase 3: turn the demo code into the gated version (statute YAMLs with verified sources, 60-query RAG eval, 30+ injection set, E2E tests).
4. New labels from CLAUDETTE (unilateral change/termination, content removal, limitation of liability, contract-by-using) — the Roblox-type terms.
5. Phases 4-7 per .agents/skills/.

## Rules that still apply
Never edit gates/, never set sign-offs, never lock. Test sets are frozen. Honest numbers only.
