---
name: phase-2-model
description: Phase 2 of UnTrap. Builds the negation-scoped hybrid features, the four LightGBM classifiers, validation-tuned thresholds, grading, exact TreeSHAP explanations and the latency benchmark. Use when the human types /phase-2-model.
---

# Phase 2 — Features, classifier, thresholds & TreeSHAP

**Goal:** a fast, explainable, CPU-only multi-label classifier that meets the proposal's
accuracy bar without test leakage. Proposal reference: §5.2–5.4, §6.1–6.2.

## Preconditions
`python gates/gate.py --phase 1b` must be PASS / PASS_WITH_WARNINGS, and the git tag
`testsets-frozen` must exist. Otherwise stop. Never open `data/challenge/` or
`data/probe/` while building or tuning. Only `eval_challenge.py` reads them.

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

## Track B — transformer on Colab Pro (after Track A passes locally)

LightGBM + TreeSHAP (tasks 1–8) is the fast, exactly-explainable path and must work first.
Track B adds a fine-tuned transformer for semantic cases (euphemistic data selling, long
negations) and is compared fairly against Track A.

9. `notebooks/02_train_transformer.ipynb` (Colab Pro, per `AGENTS.md` §8):
   - Candidates: `microsoft/deberta-v3-base`, `nlpaueb/legal-bert-base-uncased`,
     `law-ai/InLegalBERT` (Indian legal text). Multi-label head with BCE, class weights,
     max length 256, 3–5 epochs, lr sweep {1e-5, 2e-5, 3e-5}. Select on **val** macro F1.
     If time and val gains allow, try `microsoft/deberta-v3-large` on the A100.
   - Tune per-label thresholds on val; save with `tuned_on: "val"`.
   - Export the winner to ONNX + dynamic INT8; check that the INT8 val macro F1 is within
     0.01 of FP32. Write `run_card.json`.
   - Optional (only if the human approves): `notebooks/01_llm_synth.ipynb`, LLM-drafted
     train-only rows per `AGENTS.md` §9.
10. Local: `ml_engine/transformer.py` (onnxruntime CPU inference) and
    `ml_engine/ensemble.py`. The final scorer is chosen on **val** from: Track A only,
    Track B only, or a val-fitted weighted average. Explanations: TreeSHAP for the LightGBM
    part (always shown), plus token attributions for the transformer when it drives a flag
    (Integrated Gradients computed in the notebook for the report, or occlusion locally).
11. `scripts/eval/eval_transformer.py` → `reports/eval_transformer.json` (schema in
    `gates/REPORT_SCHEMAS.md`): test metrics for Track A, Track B and the ensemble side by
    side, plus INT8 CPU latency on this laptop.

12. `scripts/eval/eval_challenge.py` → `reports/eval_challenge.json`: score the **final
    scorer** (and Track A / Track B separately) on `data/challenge/challenge_v1.jsonl` and
    `data/probe/real_world_in.jsonl` (`final_labels` only). Report macro F1, per-category
    accuracy, contrast-pair accuracy, invariance consistency, probe false-alarm rate and
    bootstrap CIs. This script is the only reader of those files. Run it **once per
    finished model**, never inside a tuning loop.

## Improving a weak label honestly
If `data_selling` is below the bar, use SHAP on its false negatives to find the missing
signal, then improve features or data (more euphemistic positives in train, e.g.
"ecosystem monetization partners"). Re-tune thresholds on val. Never peek at test while
iterating — use val, or cross-validation on train.

## Quality bar
Test macro F1 ≥ 0.90 · every label F1 ≥ 0.70 (data_selling ≥ 0.85 is a stretch goal) ·
hard-negative FPR ≤ 5% on val and test · SHAP additivity ≤ 1e-9 · predict+SHAP mean ≤ 20 ms.

Track B targets (SHOULD in the gate, so Track A can pass without it): ensemble test macro
F1 ≥ 0.92 · data_selling F1 ≥ 0.85 · transformer INT8 p95 ≤ 60 ms per clause on CPU.

## Gate
Run `python gates/gate.py --phase 2`. Walkthrough: gate table, per-label metrics with CIs,
3 example SHAP explanations (one TP, one hard negative correctly cleared, one error), and
the manual SHAP review item for the human. Stop. Do not start Phase 3.
