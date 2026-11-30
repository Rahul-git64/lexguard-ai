# UnTrap Challenge Suite (`challenge_v1.jsonl`)

## 1. Purpose & Evaluation Isolation

`challenge_v1.jsonl` is UnTrap's **frozen out-of-distribution behavioural stress test** built in **Phase 1b** prior to Phase 2 modelling. Following the **CheckList** behavioural testing methodology (Ribeiro et al., *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList*, ACL 2020), it evaluates capability-specific failure modes that an ordinary random 10% split of training corpora cannot expose:

- **Minimum Functionality Tests (`MFT` — `146` items):** Focused clauses targeting specific statutory boundaries, definitional indirection, multi-label combinations, and dense-keyword fair protections.
- **Invariance Groups (`INV` — `64` groups / `192` items):** Sets of `3` paraphrases or OCR/formatting perturbations (`group_id`) whose predicted 4-label vectors must remain identical.
- **Directional Contrast Pairs (`DIR` — `160` pairs / `320` items):** Minimal-edit pairs (`pair_id`) where changing a single legal/numerical pivot (`24 hours` $\leftrightarrow$ `1 hour`, `mutually agreed` $\leftrightarrow$ `Company's Legal Head`, `prohibit` $\leftrightarrow$ `authorise`) flips at least one target label.

> **Hard Isolation Rule:** Never use `data/challenge/` for training, threshold tuning, early stopping, model selection, or feature engineering. Only `scripts/eval/testset_report.py` (integrity/leakage check) and `scripts/eval/eval_challenge.py` (Phase 2 scoring) read this file. Once tagged `testsets-frozen`, `challenge_v1.jsonl` is immutable; any future revision must be saved as `challenge_v2.jsonl` with an explicit changelog.

---

## 2. Provenance & Authorship

- **Authorship:** Every clause in `challenge_v1.jsonl` is **AI-drafted (`author: "ai-drafted"`)** from scratch in an isolated session without reading `data/custom/` or reusing any Phase 1 `template_family`, vendor list, or sentence frame, and **human-reviewed** under `docs/ANNOTATION_GUIDE.md` before `testsets-frozen`.
- **Zero Leakage Verified against `train.jsonl` & `val.jsonl`:**
  - Exact / near-duplicate overlap: **`0`**
  - Items with TF-IDF cosine similarity $\ge 0.90$ (vectorizer fit on `train.jsonl`): **`0`** (observed max cosine to `train.jsonl`: **`0.5589`**)
  - Shared Phase 1 `template_family` values: **`0`**

---

## 3. Summary Counts

- **Total items:** `658`
- **Categories:** `14` (minimum `44` items per category)
- **Contrast pairs (`DIR`):** `160` pairs (`320` items)
- **Invariance groups (`INV`):** `64` groups (`192` items)
- **Standalone `MFT` items:** `146`
- **Hard-negative fair items (`all labels == 0`):** `294`
- **Positive support per label:**
  - `auto_renewal_trap`: **`116`**
  - `data_selling`: **`111`**
  - `forced_arbitration`: **`92`**
  - `hidden_non_refundable_deposit`: **`104`**

---

## 4. Category Breakdown

| Category | Total | `DIR` | `INV` | `MFT` | Positive | Fair (`0000`) | What It Stress-Tests |
|---|---:|---:|---:|---:|---:|---:|---|
| `euphemism_data_selling` | 48 | 28 | 9 | 11 | 26 | 22 | Indirect commercial data brokering ('audience-synergy alliances', 'value-exchange') vs. contractually bound processors. |
| `negation_long_scope` | 46 | 24 | 12 | 10 | 16 | 30 | Negation cues placed 15–40 tokens ahead of trigger nouns via stacked verb/subject lists vs. affirmative equivalents. |
| `exception_flip` | 46 | 32 | 6 | 8 | 27 | 19 | Strong opening negations ('never sell', '100% refundable') flipped by carve-outs ('except to', 'save that', 'unless'). |
| `consent_mechanics` | 46 | 28 | 9 | 9 | 24 | 22 | Separate unbundled opt-in (fair) vs. pre-ticked checkboxes, passive browsing consent, or service-conditional bundling. |
| `definition_indirection` | 44 | 24 | 9 | 11 | 28 | 16 | Two-sentence clauses where a benign-looking defined term embeds data brokers, flat deposit cuts, or company adjudicators. |
| `numeric_thresholds` | 48 | 32 | 9 | 7 | 25 | 23 | Minimal numeric shifts across statutory/fairness boundaries (1h vs. 24h pre-debit notice; 45-day vs. anytime cancel). |
| `disguised_unilateral_arbitration` | 46 | 28 | 9 | 9 | 25 | 21 | Arbitrator picked by an internal committee, executive, or narrow company roster vs. independent institutional/High Court selection. |
| `deposit_forfeiture_subtle` | 46 | 28 | 9 | 9 | 25 | 21 | Compulsory flat painting deductions, lock-in whole-deposit forfeiture, and partial non-refundable caution tranches vs. receipted repairs. |
| `auto_renewal_subtle` | 46 | 28 | 9 | 9 | 25 | 21 | Silent trial rollovers, unannounced renewal tariff hikes, and postal/branch-visit cancellation barriers vs. 1-click exit + 24h alert. |
| `indian_register` | 48 | 24 | 15 | 9 | 29 | 19 | Indian English & Hinglish phrasing, ₹/Rs./INR lakh notation, pagdi/biana/pucca receipt idioms, e-NACH, and UPI AutoPay. |
| `buried_long_context` | 44 | 20 | 9 | 15 | 25 | 19 | 150–380 word operational passages burying one predatory sentence inside benign boilerplate (plus clean long counterparts). |
| `scary_but_fair` | 50 | 12 | 15 | 23 | 6 | 44 | Dense concentration of trigger words (AutoPay, forfeiture, sole arbitrator, data brokers, non-refundable) in consumer-protective clauses. |
| `noise_ocr` | 54 | 0 | 54 | 0 | 42 | 12 | Invariance groups pairing clean clauses with realistic OCR character confusions, ALL CAPS, broken line wraps, and bullet fragments. |
| `multi_label` | 46 | 12 | 18 | 16 | 41 | 5 | Clauses and passages simultaneously triggering 2–4 predatory labels (plus minimal contrast edits isolating single labels). |

---

## 5. Reference

- Marco Tulio Ribeiro, Tongshuang Wu, Carlos Guestrin, and Sameer Singh. 2020. *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList.* In Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (ACL 2020), pages 4902–4912.
