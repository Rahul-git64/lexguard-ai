---
name: phase-2-model
description: Phase 2 of UnTrap. Builds the negation-scoped hybrid features, the four LightGBM classifiers, validation-tuned thresholds, grading, exact TreeSHAP explanations and the latency benchmark. Use when the human types /phase-2-model.
---

# Phase 2 — Features, classifier, thresholds & TreeSHAP

**Goal:** a fast, explainable, CPU-only multi-label classifier that meets the proposal's
accuracy bar without test leakage. Proposal reference: §5.2–5.4, §6.1–6.2.

## Preconditions
`python gates/gate.py --phase 1` must be PASS / PASS_WITH_WARNINGS. Otherwise stop.

## Tasks
1. `ml_engine/features.py`
   - `apply_negation_scope(text, window=14)`: cues `not, no, never, without, zero,
     neither, cannot, n't`; prefix up to 14 following content tokens with `NEG_`; stop at
     `[.!?;:\n]` or `but, however, except, unless, although, whereas`.
   - Negation-preserving stopword removal.
   - TF-IDF (word 1–2 grams) on the scoped text + 22 structural/polarity features
     (INR amounts, UPI/NACH/AutoPay mentions, forum-waiver cues, affirmative vs negated
     polarity …). **No length features** (`char_len_log`, `word_count_log`).
   - Expose `feature_names()` so the audit can prove length features are absent.
2. `ml_engine/train.py`: one LightGBM binary model per label, `scale_pos_weight =
   neg/pos`, `min_child_samples=10`, `colsample_bytree=0.7`, early stopping on **val**
   with a minimum of 20 iterations. Save models, vectorizer and feature metadata to
   `artifacts/model/`.
3. `ml_engine/thresholds.py`: per-label threshold that maximises F1 on **val** subject to
   hard-negative FPR ≤ 5% on val. Save to `artifacts/model/thresholds.json` with
   `{"tuned_on": "val", "thresholds": {...}, "created": ...}`.
4. `ml_engine/predict.py`: clause → probabilities, labels, and a document grade A–F.
   Borderline probabilities (0.40 ≤ p < 0.75) map to grade C, not F. Document the grade
   mapping in `docs/MODEL_CARD.md`.
5. `ml_engine/explain.py`: exact TreeSHAP (`shap.TreeExplainer`) per flagged label;
   return top tokens with weights mapped back to readable n-grams (`NEG_sell` → "not … sell").
6. Eval scripts (schemas in `gates/REPORT_SCHEMAS.md`):
   - `scripts/eval/eval_model.py` → `reports/eval_model.json` — the **only** file that reads
     the test split. Include 1,000-resample bootstrap CI for macro F1 and a negation
     stress suite from `tests/fixtures/negation_stress.jsonl` (include the 7-verb sentence
     from proposal §8.1 as a known hard case).
   - `scripts/eval/bench_latency.py` → `reports/latency.json` (100 clauses, 10 warm-up runs).
   - `scripts/eval/shap_check.py` → `reports/shap_check.json` (additivity on every test row).
7. `docs/MODEL_CARD.md`: intended use, data, metrics with CIs, thresholds, known failures.
8. Tests: `tests/test_features.py` (negation scope edge cases: window end, punctuation,
   contrast words, stacked verb lists) and `tests/test_model.py` (artefacts load,
   thresholds metadata says val, grades monotonic in probability, SHAP additivity on 5
   rows). ≥ 8 tests total.

## Improving a weak label honestly
If `data_selling` is below the bar, use SHAP on its false negatives to find the missing
signal, then improve features or data (more euphemistic positives in train, e.g.
"ecosystem monetization partners"). Re-tune thresholds on val. Never peek at test while
iterating — use val, or cross-validation on train.

## Quality bar
Test macro F1 ≥ 0.90 · every label F1 ≥ 0.70 (data_selling ≥ 0.85 is a stretch goal) ·
hard-negative FPR ≤ 5% on val and test · SHAP additivity ≤ 1e-9 · predict+SHAP mean ≤ 20 ms.

## Gate
Run `python gates/gate.py --phase 2`. Walkthrough: gate table, per-label metrics with CIs,
3 example SHAP explanations (one TP, one hard negative correctly cleared, one error), and
the manual SHAP review item for the human. Stop. Do not start Phase 3.
