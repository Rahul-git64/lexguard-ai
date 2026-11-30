# Model Card — UnTrap Multi-Label Predatory Clause Engine

## 1. Intended Use & Scope

**UnTrap** detects four statutory categories of predatory or unfair contract clauses in Indian consumer agreements, SaaS checkout flows, privacy policies, and residential tenancy leases entirely on local CPU (`100%` offline at inference time):

1. `auto_renewal_trap` — Silent trial-to-paid conversions, recurring UPI AutoPay / e-NACH charges without advance pre-debit notice, and asymmetric cancellation friction (e.g., postal mail, physical branch/warehouse visits, or $\ge 30$-day written notice lock-ins).
2. `data_selling` — Commercial sale, rental, trade, brokering, or non-anonymized third-party advertising/marketing transfer of personal data, or bundled/irrevocable consent.
3. `forced_arbitration` — Unilateral company/lender/landlord appointment of a sole arbitrator or purported waiver of statutory Consumer Commissions / Rent Courts.
4. `hidden_non_refundable_deposit` — Non-refundable security deposits, mandatory painting/cleaning deductions irrespective of actual damage, and fixed termination forfeitures.

> **Not Legal Advice:** UnTrap provides automated informational risk triage and exact feature attributions; it does not replace review by an advocate enrolled under the Advocates Act, 1961.

---

## 2. Architecture

### 2.1 Track A — Hybrid Negation-Scoped LightGBM + Exact TreeSHAP (`ml_engine/`)
- **Feature Representation (`6,022` features; zero length proxies):**
  - **Negation-Scoped Word 1–2 Gram TF-IDF (`6,000` features, `sublinear_tf=True`):** Clause-level negation cues (`not`, `no`, `never`, `zero`, `neither`, `nor`, `cannot`, `none`, `nothing`, `*n't`) prefix up to `window = 14` subsequent content tokens with `NEG_` (`NEG_sell` $\rightarrow$ `"not … sell"`). Prepositional `without` scopes across its noun phrase (`window = 6`, terminating at `and`) so constructs like *"without prior alert and grants permission to sell"* never falsely negate downstream predicates. Scope resets at clause punctuation (`[.!?;:\n]`) and contrast conjunctions (`but`, `however`, `except`, `unless`, `although`, `whereas`). Bare digit tokens are excluded (`token_pattern=r"(?u)\b[A-Za-z][A-Za-z0-9_]+\b"`), and all length proxies (`char_len`, `word_count`) are strictly excluded (`length_features_present = false`).
  - **22 Polarity-Aware Structural Features:** Capture statutory mechanisms (silent rollover, cancellation friction, sentence-scoped third-party marketing transfer, unilateral arbitrator appointment, forum waivers, forfeiture/painting deductions, fair-practice safeguards, and net affirmative-vs.-negated clause polarity).
- **Classifiers:** Four independent class-weighted `LightGBM` binary boosters (`scale_pos_weight = neg / pos`, `min_child_samples = 10`, `colsample_bytree = 0.7`, `seed = 42`), early-stopped on `val` PR-AUC with `min_iterations = 20`.
- **Explainability:** Exact log-odds **TreeSHAP** (`shap.TreeExplainer`) satisfying $\phi_0^{(k)} + \sum_{i=1}^M \phi_i^{(k)}(x) = f_k(x)$ to floating-point machine precision ($\le 10^{-10}$), highlighting active clause features mapped to human-readable phrases.

### 2.2 Track B — Fine-Tuned Legal Transformer (ONNX Dynamic INT8) & Global Ensemble
- **Training (`notebooks/02_train_transformer.ipynb` on Colab Pro A100):** Sweeps `microsoft/deberta-v3-base`, `nlpaueb/legal-bert-base-uncased`, and `law-ai/InLegalBERT` across learning rates $\{10^{-5}, 2\times 10^{-5}, 3\times 10^{-5}\}$ (`max_length = 256`, class-weighted BCE), selecting the winner strictly on `val` macro F1, re-evaluating stability across seeds `{42, 43, 44}`, and exporting the pre-declared **seed-42** checkpoint to CPU ONNX dynamic INT8 (`artifacts/transformer/`).
- **Ensemble (`ml_engine/ensemble.py`):** Selects a **single global convex weight** $w \in \{0.0, 0.1, \dots, 1.0\}$ shared across all 4 labels ($p = w\,p_{\text{LGBM}} + (1 - w)\,p_{\text{INT8}}$) strictly on `val.jsonl` to prevent per-label overfitting on modest validation positive counts (`10–23` positives per label).

---

## 3. Monotonic Document & Clause Severity Grading (`Grade A` – `Grade F`)

Let $p_{\max} = \max_{k} p_k$ denote the highest calibrated label probability across the four categories and $n_{\text{high}} = |\{k : p_k \ge 0.75\}|$:

| Grade | Probability Condition | Operational Meaning & Extension UX |
| :--- | :--- | :--- |
| **`Grade A`** | $p_{\max} < 0.20$ | Clean / consumer-protective terms; extension remains completely silent. |
| **`Grade B`** | $0.20 \le p_{\max} < 0.40$ | Low risk, below borderline threshold; extension remains completely silent. |
| **`Grade C`** | $0.40 \le p_{\max} < 0.75$ | **Borderline band** (isolated in `Grade C`, never escalated to `D` or `F`; triggers HITL confirmation in Phase 5; extension stays silent). |
| **`Grade D`** | $0.75 \le p_{\max} < 0.88$ and $n_{\text{high}} < 2$ | Single high-confidence predatory trap; triggers corner toast in extension. |
| **`Grade F`** | $p_{\max} \ge 0.88$ or $n_{\text{high}} \ge 2$ | Severe or multi-trap predatory contract; triggers corner toast in extension. |

The accompanying continuous `risk_score` $\in [0, 100]$ is defined monotonically as $100 \times \min\!\big(1,\, 0.85\,p_{\max} + 0.05\sum_{j > 1} p_{(j)}\big)$.

---

## 4. Training Data, Calibration & Evaluation Summary

- **Dataset Provenance:** Trained and calibrated strictly on leakage-free Phase 1 splits (`data/processed/train.jsonl` and `data/processed/val.jsonl`; zero exact, near-duplicate, or `template_family` overlap across splits; see [DATA_CARD.md](file:///c:/Untrap-main/docs/DATA_CARD.md)).
- **No LLM Synthetic Training Data:** Zero `llm_synth` rows were used (`llm_synthetic_rows_used = 0`). Evaluating open-weight synthetic paraphrases for rare euphemistic `data_selling` constructs under `AGENTS.md` §9 audit controls is reserved for future work.
- **Threshold Calibration (`artifacts/model/thresholds.json`):** Per-label decision thresholds $\tau_k$ are tuned strictly on **`val`** (`tuned_on = "val"`) to maximize per-label $F_1$ subject to joint clause-level hard-negative FPR $\le 5\%$ on `val`.
- **Quantitative Benchmarks (Track A — updated automatically upon evaluation):**
  - *Populated from `reports/eval_model.json`, `reports/latency.json`, and `reports/shap_check.json` below.*

<!-- METRICS_TABLE_START -->
*(Pending initial Track A evaluation run)*
<!-- METRICS_TABLE_END -->

---

## 5. Known Limitations & Failure Modes

1. **Finite Lexical Negation Window (`window = 14`):** Extremely long stacked verb/noun enumerations where the target noun (`advertisers` / `brokers`) appears $> 14$ content tokens after `not` (such as the 19-content-token 7-verb stress test in `tests/fixtures/negation_stress.jsonl`) exceed the fixed lexical window in Track A; syntactic dependency scoping or Track B's self-attention addresses long-range negation.
2. **Euphemistic Commercial Sharing (`data_selling`):** Privacy policies often mask commercial monetization behind vague ecosystem phrasing (*"select value-exchange partners"* or multi-paragraph defined terms). Track B (fine-tuned transformer + global ensemble) specifically targets semantic recall on euphemistic `data_selling`.
3. **Small Held-Out Positive Support (`10–23` positives per label):** A single false negative or false positive shifts per-label $F_1$ by $\sim 0.04\text{–}0.05$; 1,000-resample bootstrap 95% confidence intervals (`seed = 42`) and the 600+ item Phase 1b challenge suite + real-world Indian probe (`eval_challenge.py`) provide broader statistical power.
