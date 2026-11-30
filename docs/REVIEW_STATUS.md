# UnTrap: status for faculty review

UnTrap flags four kinds of predatory clauses in Indian consumer contracts: auto-renewal
traps, data selling, forced arbitration and hidden non-refundable deposits. It explains
each flag with TreeSHAP and links it to Indian statutes. Everything runs offline on a CPU.

Every number below comes from a file in `reports/` or `gates/reports/`. Each target comes
from `gates/thresholds.yaml`, which the human owns.

## 1. Gate status (from `gates/PROGRESS.md`)

| Phase | What it covers | Gate verdict |
|---|---|---|
| 0 | Foundation and tooling | PASS |
| 1 | Dataset construction and leakage prevention | PASS_WITH_WARNINGS |
| 1b | Hard test sets (challenge suite and real-world probe) | FAIL (not yet complete) |
| 2–7 | Model, legal grounding, OCR, agents, extension, release | not run |

Phase 1's only warning: three labels have fewer than 20 test positives
(auto_renewal_trap 11, forced_arbitration 10, hidden_non_refundable_deposit 10). The
minimum of 8 passes, so confidence intervals are wide.

## 2. Dataset (`reports/data_report.json`)

| Measure | Result | Target |
|---|---|---|
| Unified rows | 5347 | ≥ 4500 |
| Train share | 0.7995 | 0.78–0.82 |
| Schema violations | 0 | 0 |
| Cross-split exact / near duplicates | 0 / 0 | 0 / 0 |
| Hard negatives (total / val / test) | 329 / 33 / 36 | ≥ 200 / ≥ 14 / ≥ 20 |

## 3. CUAD audit story (`data/audit/AUDIT_NOTES.md`)

A second AI model reviewed the labels, and the author read and approved every disputed
row. A 50-row stratified sample came back 48/50 correct, and both errors were CUAD rows.
A focused 25-row CUAD spot-check came back **0/25 correct**. CUAD's "deposit" rows were
business-to-business liquidated-damages and termination fees. Its "auto-renewal" rows
were mutual renewal notices. Neither matches the consumer definition of these labels.

**Decision:** all CUAD rows were excluded (128 rows, rule `cuad_excluded_after_audit`).
New AI-drafted Indian template families, with fair counterparts, replaced the lost
support. **Consequence:** `hidden_non_refundable_deposit` is now trained only on
AI-drafted text. Real-world transfer must be shown on the human-verified probe set,
which is still empty.

## 4. Track A model, before the Phase 2 gate (`reports/eval_model.json`, `latency.json`, `shap_check.json`)

Thresholds were tuned on val. All results are on the held-out test split (536 rows).

| Measure | Result | Target | Met? |
|---|---|---|---|
| Macro F1 | 0.6984 | ≥ 0.90 | No |
| Bootstrap 95% CI of macro F1 | [0.5625, 0.791] | lower bound ≥ 0.85 | No |
| F1 auto_renewal_trap | 0.6667 | ≥ 0.70 | No |
| F1 data_selling | 0.5714 | ≥ 0.70 (stretch 0.85) | No |
| F1 forced_arbitration | 0.8889 | ≥ 0.70 | Yes |
| F1 hidden_non_refundable_deposit | 0.6667 | ≥ 0.70 | No |
| Hard-negative FPR, val | 0.0303 | ≤ 0.05 | Yes |
| Hard-negative FPR, test | 0.1111 | ≤ 0.05 | No |
| Negation stress pass rate | 0.6667 (4/6) | ≥ 0.80 | No |
| Length-proxy features present | false | false | Yes |
| SHAP additivity error (max) | 5.29e-11 | ≤ 1e-9 | Yes |
| Predict + SHAP mean / p95 (ms) | 30.164 / 36.144 | ≤ 20 / ≤ 20 | No |
| Predict only mean / p95 (ms) | 1.636 / 3.019 | (no target) | — |

Track A was retrained (seed 42) so the saved featurizer matches the installed
scikit-learn. Every test metric above came out exactly the same as before the retrain.
Only latency changed, because it is re-measured on each run.

**Summary:** the explanation machinery works: SHAP additivity is exact and predictions
need no length shortcuts. Accuracy is well short of target, especially for data selling.
False alarms on tricky fair clauses are too high on test. The Colab transformer (Track B)
and the val-chosen ensemble are built to close this gap. Their test results will be in
`reports/eval_transformer.json` once the export is installed.

## 4b. Hard challenge suite (`reports/eval_challenge.json`)

The challenge suite was frozen (tag `testsets-frozen`) and then scored once, with
Track A only. All 658 items were scored (coverage 1.0). The real-world probe has no
verified rows yet, so it reports n = 0.

| Measure | Result | Target | Met? |
|---|---|---|---|
| Macro F1 (95% bootstrap CI) | 0.5967 [0.5529, 0.6353] | ≥ 0.80 | No |
| F1 auto_renewal_trap / data_selling | 0.5864 / 0.4348 | — | — |
| F1 forced_arbitration / hidden_non_refundable_deposit | 0.6893 / 0.6762 | — | — |
| Contrast-pair accuracy (both items right, 160 pairs) | 0.3125 | ≥ 0.80 | No |
| Invariance consistency (64 groups) | 0.4688 | ≥ 0.90 | No |

Accuracy by category counts an item as correct only if all four labels are right. The
target is ≥ 0.60 per category. Eight of the 14 categories miss it:
multi_label 0.3696, euphemism_data_selling 0.4583, negation_long_scope 0.4783,
scary_but_fair 0.5400, disguised_unilateral_arbitration 0.5652, indian_register 0.5833,
exception_flip 0.5870, buried_long_context 0.5909. These six meet it:
auto_renewal_subtle 0.6087, consent_mechanics 0.6087, definition_indirection 0.6591,
noise_ocr 0.6667, deposit_forfeiture_subtle 0.6957, numeric_thresholds 0.7292.

**The five worst errors share one pattern:** each misses `auto_renewal_trap` with a
model probability of about 0.0001. Two are long passages that hide a silent e-NACH
renewal (ch_v1_0473, ch_v1_0486). Three are multi-label clauses where the other labels
were caught (ch_v1_0652, ch_v1_0654, ch_v1_0656). Track A does not pick up renewal
traps phrased as "e-NACH", "pre-debit alerts waived" or "cancel only by post". These
scores are far too low for any threshold change to catch.

Compared with the in-distribution test split (macro F1 0.6984), the suite exposes
weaknesses the test split hides: contrast pairs and paraphrase consistency. Nothing was
changed in response to these results.

## 5. Known failure mode: fair subscription flagged

In the local demo, the "Fair subscription" sample offers optional arbitration with a
mutually appointed arbitrator and keeps the Consumer Commission open. Track A still flags
it as `forced_arbitration`, which lowers the grade to D. The model reacts to the word
"arbitration" and misses the context that makes the clause fair. This is the same weakness
behind the 0.1111 test hard-negative FPR and the negation-stress misses. We are reporting
this failure, not tuning around it: the demo samples and thresholds were left unchanged.

## 6. What is still needed

- **1b:** the challenge suite now builds and passes its own structural and leakage
  checks. It is committed at `5bc00f6`, ready for the human `testsets-frozen` tag. Still
  needed: `scripts/eval/testset_report.py` and `tests/test_testsets.py`; ≥ 80
  real-world probe clauses from ≥ 20 public sources, each verified by a human; and the
  human sign-offs.
- **2:** install the transformer export and run `ml_engine.ensemble` (val only). Run
  `eval_model`, `eval_challenge` and `eval_transformer`. Cut SHAP latency to ≤ 20 ms.
  Complete the manual SHAP review (10 TP / 10 FP / 10 FN).
- **3:** statute corpus with provenance, RAG and guardrail evals, E2E suite, and human
  verification of every statute against an official source.
- **4:** local PDF/OCR ingestion with character-error-rate fixtures.
- **5:** agent orchestrator, verifier gate, n8n kill-switch with user confirmation.
- **6:** Next.js web UI and MV3 Chrome extension, with a Playwright eval.
- **7:** regenerate all reports, audit every number in the proposal, clean-clone test,
  and demo rehearsal.

*Informational only, not legal advice.*
