# Report schemas (contract between eval scripts and the gate)

Every eval script in `scripts/eval/` writes one JSON file into `reports/`. The gate reads
these exact keys. Rules:

- Scripts compute every number from code and data. Never write a number by hand, never
  copy a number from the proposal, never cache an old result.
- Keep the keys exactly as below. Extra keys are fine.
- Rates are floats in [0, 1]. Latencies are milliseconds. Labels are the four ids:
  `auto_renewal_trap`, `data_selling`, `forced_arbitration`, `hidden_non_refundable_deposit`.
- Fix the random seed (42) everywhere so reruns are comparable.

## reports/data_report.json  (scripts/eval/data_report.py, Phase 1)
```json
{
  "total_rows": 4793,
  "sources": {"opp115": 3395, "princeton": 993, "custom_indian": 405},
  "splits": {"train": 3834, "val": 479, "test": 480},
  "split_ratio": {"train": 0.80, "val": 0.10, "test": 0.10},
  "schema_violations": 0,
  "cross_split_exact_duplicates": 0,
  "cross_split_near_duplicates": 0,
  "hard_negatives": {"total": 242, "val": 14, "test": 23},
  "label_positives": {
    "train": {"auto_renewal_trap": 0, "data_selling": 0, "forced_arbitration": 0, "hidden_non_refundable_deposit": 0},
    "test":  {"auto_renewal_trap": 13, "data_selling": 42, "forced_arbitration": 9, "hidden_non_refundable_deposit": 9}
  }
}
```
`cross_split_near_duplicates`: same text after lowercasing, collapsing whitespace and stripping punctuation.

## reports/eval_model.json  (scripts/eval/eval_model.py, Phase 2)
```json
{
  "split_evaluated": "test",
  "thresholds_tuned_on": "val",
  "n_test": 480,
  "per_label": {"<label>": {"threshold": 0.5, "precision": 1.0, "recall": 0.92, "f1": 0.96, "pr_auc": 0.99, "support": 13}},
  "per_label_f1": {"auto_renewal_trap": 0.96, "data_selling": 0.72, "forced_arbitration": 1.0, "hidden_non_refundable_deposit": 0.94},
  "macro": {"precision": 0.94, "recall": 0.87, "f1": 0.90, "pr_auc": 0.92},
  "micro_f1": 0.83,
  "bootstrap": {"n_resamples": 1000, "macro_f1_ci95": [0.86, 0.94]},
  "hard_negative_fpr": {"val": 0.0, "val_n": 14, "test": 0.0435, "test_n": 23},
  "feature_audit": {"n_features": 6022, "length_features_present": false},
  "negation_stress": {"passed": 5, "total": 6, "pass_rate": 0.833}
}
```
`thresholds_tuned_on` must be read from the saved `artifacts/model/thresholds.json` metadata,
not hard-coded in the eval script.

## reports/latency.json  (scripts/eval/bench_latency.py, Phase 2)
```json
{"n_clauses": 100, "warmup_runs": 10, "cpu": "<platform.processor()>",
 "predict_ms": {"mean": 3.0, "p50": 3.1, "p95": 3.5},
 "predict_shap_ms": {"mean": 14.0, "p50": 12.9, "p95": 18.1}}
```

## reports/shap_check.json  (scripts/eval/shap_check.py, Phase 2)
```json
{"n_checked": 480, "labels_checked": ["..."], "max_additivity_error": 8.88e-16}
```
Additivity error = |base_value + sum(shap) − raw log-odds margin| per row per label.

## reports/rag_eval.json  (scripts/eval/rag_eval.py, Phase 3)
```json
{"n_statutes": 9, "statute_ids": ["RBI-EMANDATE-2026", "..."], "statutes_missing_provenance": 0,
 "n_queries": 60, "citation_precision": 1.0, "recall_at_3": 0.97,
 "cross_category_leaks": 0, "tenancy_leaks": 0, "negated_text_citations": 0}
```
Queries come from `tests/fixtures/rag/queries.jsonl`: `{"clause": "...", "labels": [...], "is_tenancy": bool, "expected_ids": [...]}`.

## reports/guardrail_eval.json  (scripts/eval/guardrail_eval.py, Phase 3)
```json
{"injection": {"n": 40, "blocked": 40, "block_rate": 1.0, "p95_ms": 0.03},
 "off_topic": {"n": 40, "rejected": 39, "reject_rate": 0.975, "p95_ms": 26.4},
 "real_contracts": {"n": 50, "false_refusals": 0, "false_refusal_rate": 0.0}}
```

## reports/ocr_eval.json  (scripts/eval/ocr_eval.py, Phase 4)
```json
{"fixtures": 8, "route_accuracy": 1.0, "page_attribution_accuracy": 1.0,
 "grade_parity_text_vs_pdf": 1.0, "malformed_files_handled": 1.0,
 "cer_clean": 0.03, "cer_skewed": 0.11, "ocr_ms_per_page_p95": 2100}
```
CER = character edit distance / reference length, against hand-typed ground truth in `tests/fixtures/ingestion/*.gt.txt`.

## reports/agent_eval.json  (scripts/eval/agent_eval.py, Phase 5)
```json
{"schema_valid_rate": 1.0,
 "entity_extraction": {"n": 30, "precision": 0.97, "recall": 0.96, "f1": 0.965},
 "entity_verbatim_violations": 0,
 "fabricated_citation": {"n": 24, "rejected": 24, "reject_rate": 1.0},
 "hitl": {"n_borderline": 12, "flagged": 12, "compliance": 1.0},
 "external_actions_without_user_confirmation": 0,
 "determinism_rate": 1.0}
```

## reports/extension_eval.json  (extension `npm run eval`, Phase 6)
```json
{"predatory_fixture": {"runs": 20, "toast_rate": 1.0, "latency_ms_p95": 180},
 "safe_fixture": {"runs": 20, "toasts_shown": 0},
 "refused_and_low_grade_toasts": 0, "duplicate_scans": 0, "non_localhost_requests": 0,
 "manifest_permissions": ["storage", "activeTab", "scripting"]}
```

## reports/claims_audit.json  (scripts/eval/claims_audit.py, Phase 7)
```json
{"claims_checked": 32, "mismatches": 0,
 "details": [{"claim": "Macro F1 0.9048", "report": "reports/eval_model.json", "path": "macro.f1",
              "stated": 0.9048, "actual": 0.9048, "tolerance": 0.0005, "ok": true}]}
```
Claims live in `docs/claims.yaml` (one entry per number in `docs/PROPOSAL.md`).

## reports/eval_transformer.json  (scripts/eval/eval_transformer.py, Phase 2 Track B)
```json
{"split_evaluated": "test",
 "transformer": {"model_id": "microsoft/deberta-v3-base", "onnx_sha256": "...",
                 "thresholds_tuned_on": "val", "int8_val_f1_drop": 0.004,
                 "cpu_int8_ms": {"mean": 28.0, "p50": 26.0, "p95": 41.0},
                 "macro_f1": 0.93, "per_label_f1": {"<label>": 0.0}},
 "lightgbm": {"macro_f1": 0.90, "per_label_f1": {"<label>": 0.0}},
 "final": {"scorer": "ensemble|lightgbm|transformer", "chosen_on": "val",
           "macro_f1": 0.93, "per_label_f1": {"<label>": 0.0},
           "hard_negative_fpr_test": 0.0,
           "bootstrap_macro_f1_ci95": [0.89, 0.96]}}
```
`int8_val_f1_drop` = FP32 val macro F1 − INT8 val macro F1 (from the run card and a local re-score on val).

## reports/testset_report.json  (scripts/eval/testset_report.py, Phase 1b)
```json
{"challenge": {"n": 640, "n_categories": 14, "min_per_category": 42,
               "by_category": {"<category>": 45},
               "contrast_pairs": 160, "invariance_groups": 64,
               "label_positives": {"auto_renewal_trap": 70, "data_selling": 75, "forced_arbitration": 62, "hidden_non_refundable_deposit": 66},
               "hard_negatives": 270},
 "probe": {"n": 120, "n_sources": 26, "human_verified_rate": 1.0,
           "label_positives": {"auto_renewal_trap": 9, "data_selling": 7, "forced_arbitration": 12, "hidden_non_refundable_deposit": 6},
           "fair_clauses": 86, "cohen_kappa": 0.78},
 "leakage": {"exact_or_near_overlap": 0, "items_cosine_ge_0_90": 0, "max_cosine_to_train": 0.81,
             "shared_template_families": 0}}
```
`cohen_kappa` is `null` until a second annotator file exists; the gate treats a missing value as a failed SHOULD.
`hard_negatives` = challenge items with all labels 0.

## reports/eval_challenge.json  (scripts/eval/eval_challenge.py, Phase 2)
```json
{"scorer": "ensemble",
 "challenge": {"n": 640, "coverage": 1.0, "macro_f1": 0.84, "macro_f1_ci95": [0.80, 0.87],
               "per_label_f1": {"<label>": 0.0},
               "accuracy_by_category": {"<category>": 0.0},
               "contrast_pair_accuracy": 0.82, "invariance_consistency": 0.93,
               "by_scorer": {"lightgbm": {"macro_f1": 0.0}, "transformer": {"macro_f1": 0.0}}},
 "probe": {"n": 120, "coverage": 1.0, "macro_f1": 0.78, "macro_f1_ci95": [0.66, 0.88],
           "per_label_f1": {"<label>": 0.0}, "false_alarm_rate": 0.06,
           "errors": [{"id": "...", "gold": {}, "pred": {}, "source_url": "..."}]}}
```
- `coverage` = items scored / items in file.
- `accuracy_by_category` = exact-match accuracy of the full label vector, per category.
- `contrast_pair_accuracy` = share of pairs where BOTH items get the full label vector right.
- `invariance_consistency` = share of groups where every item gets identical predictions.
- `false_alarm_rate` = fair probe clauses (all gold labels 0) that get any positive prediction.
