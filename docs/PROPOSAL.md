# Project Proposal: UnTrap — A Privacy-First, Explainable Multi-Agent System for Automated Detection and Remediation of Predatory Fine Print under Indian Law

---

## 1. Executive Abstract

**UnTrap** is a local-first, multi-agent compliance and consumer-protection system engineered to detect, explain, legally ground, and remediate deceptive dark patterns in Indian consumer contracts, SaaS billing terms, privacy policies, and residential tenancy agreements. Unlike cloud-hosted Large Language Model (LLM) wrappers—which introduce third-party privacy exposure, multi-second latency, opaque verdicts, and fabricated legal citations—UnTrap executes a hybrid lexical-structural **LightGBM** multi-label classifier with exact **TreeSHAP** token attribution entirely on local CPU in **~14 ms per clause**.

Flagged clauses are routed through a strictly scoped **Retrieval-Augmented Generation (RAG)** index of Indian statutes, a **4-stage adversarial refusal pipeline**, and a **4-agent orchestration architecture** featuring a deterministic **Verifier Gate** that validates every statutory citation and extracted financial entity before generating formal dispute notices, redline counter-clauses, or automated 48-hour subscription kill-switch hooks via **n8n**. To eliminate adoption friction, the final delivery layer operates as a **silent-by-default Manifest V3 Chrome extension** and **local PDF/OCR scanner** that remains completely invisible on safe agreements and alerts users only when high-risk traps are detected at the point of consent.

---

## 2. Problem Statement & Indian Regulatory Context

### 2.1 The Consumer Fine-Print Asymmetry

Standard-form digital contracts, checkout modals, and urban lease agreements routinely embed unconscionable or statutorily void clauses across four high-harm categories:

1. **Auto-Renewal / Subscription Traps:** Silent conversion of free trials into recurring UPI AutoPay or NACH debits without advance alerts, paired with asymmetric cancellation friction (e.g., requiring physical postal letters or phone queues to cancel an online sign-up).
2. **Unauthorized Data Selling & Bundled Consent:** Tying core service access to irrevocable third-party sale or brokering of behavioral telemetry, contact lists, or KYC records.
3. **Forced Unilateral Arbitration:** Requiring disputes to be adjudicated solely by an arbitrator unilaterally appointed by the company or landlord while purporting to waive statutory access to Consumer Commissions or Rent Courts.
4. **Hidden / Non-Refundable Deposits & Punitive Forfeitures:** Confiscating 100% of security deposits or deducting arbitrary flat refurbishment/painting levies irrespective of actual proven damages.

### 2.2 Statutory Grounding (Current as of November 2026)

UnTrap grounds all compliance evaluations in active Indian statutory and regulatory instruments rather than generic Western legal templates:

* **RBI Digital Payments – E-mandate Framework, 2026** (`RBI/CO.DPSS.POLC.No.S56/02.14.003/2026-27`, issued April 21, 2026, consolidating prior 2019–2022 circulars): Mandates one-time Additional Factor of Authentication (AFA) during mandate registration, mandatory pre-transaction notifications at least **24 hours prior to debit** with an explicit opt-out mechanism, post-debit confirmations, and per-cycle AFA for recurring payments exceeding **₹15,000** (or **₹1,00,000** for insurance premiums, mutual fund SIPs, and credit card bills).
* **CCPA Guidelines for Prevention and Regulation of Dark Patterns, 2023** (notified November 30, 2023 under Section 18 of the Consumer Protection Act, 2019): Explicitly prohibits 13 deceptive practices listed in Annexure 1, including *Subscription Trap*, *Drip Pricing*, *Basket Sneaking*, and covert *SaaS Billing*.
* **Digital Personal Data Protection (DPDP) Act, 2023 & DPDP Rules, 2025** (`G.S.R. 846(E)`, notified November 13, 2025): Establishes strict requirements for free, specific, informed, and unambiguous consent (Section 6) and mandatory data erasure upon withdrawal (Sections 8 & 12). Under the gazetted 18-month phased commencement timeline, Consent Manager registration (Rule 4) entered force on **November 13, 2026**, with full Data Fiduciary consent and erasure enforcement commencing **May 13, 2027**.
* **Arbitration and Conciliation Act, 1996 (Section 12(5) read with Seventh Schedule):** Renders unilateral appointment of an interested sole arbitrator statutorily invalid.
* **Indian Contract Act, 1872 (Section 74):** Restricts recovery on penalty or forfeiture clauses to reasonable compensation not exceeding actual proven loss.
* **Tamil Nadu Regulation of Rights and Responsibilities of Landlords and Tenants (TNRRRLT) Act, 2017 (Sections 11, 15, 34 & 40):** Prohibits arbitrary non-refundable painting/wear-and-tear deposit deductions and vests tenancy dispute jurisdiction in the Rent Authority and Rent Court.

### 2.3 Why Existing AI Approaches Fail

| Failure Mode | Typical Cloud LLM Legal Wrapper | UnTrap Design Resolution |
| --- | --- | --- |
| **Data Privacy** | Uploads personal leases, rent amounts, and identity documents to remote third-party inference servers. | 100% local CPU execution for OCR, classification, TreeSHAP, and vector retrieval. |
| **Latency & Background Viability** | 1.5–5.0 s per request; cost-prohibitive to run continuously on checkout modals. | `3.00 ms` classification (`13.97 ms` with exact TreeSHAP); enables silent DOM interception. |
| **Legal Hallucination** | Freely fabricates repealed sections, foreign statutes, or mismatched remedies. | Strict category-scoped retrieval over a verified 9-statute vector index + deterministic Verifier Gate. |
| **Negation Blindness & Shortcuts** | Keyword heuristics flag safe consumer-friendly clauses (*"We do NOT sell data to third-party brokers"*). | `window=14` negation-scoped tokenization + curated hard-negative training slice (`0.00%` Val FPR). |
| **Unverifiable Decisions** | Black-box natural-language rationalization prone to post-hoc confabulation. | Exact game-theoretic **TreeSHAP** log-odds attribution per token (additivity error $\le 10^{-15}$). |

---

## 3. Research & Engineering Objectives

1. **High-Precision Multi-Label Classification:** Achieve $\ge 0.90$ held-out Macro F1 across the four predatory risk categories while keeping validation false-positive rate (FPR) on negated safe clauses at $\le 5\%$.
2. **Sub-20 ms Local Explainability:** Deliver exact token-level TreeSHAP explanations at $\le 20\text{ ms}$ mean CPU latency without GPU dependencies.
3. **Zero-Hallucination Statutory Scoping:** Guarantee 100% citation grounding against the verified Indian statutory corpus with zero cross-category or jurisdictional leakage (e.g., preventing state tenancy statutes from leaking into SaaS or coaching contracts).
4. **Adversarial & Out-of-Domain Resilience:** Refuse prompt-injection / citation-fabrication attacks in $< 1\text{ ms}$ and reject non-contract text before inference.
5. **Verified Multi-Agent Remediation & Passive Delivery:** Extend the core engine into a 4-agent state machine supporting multimodal ingestion (digital PDFs + scanned images via local OCR), automated n8n subscription kill-switch arming, and silent-by-default browser interception.

---

## 4. End-to-End Multi-Agent System Architecture

Rather than treating "agents" as an unstructured LLM prompt chain, UnTrap implements a **deterministic, typed multi-agent state machine** (`UnTrapState`) where each agent has an isolated responsibility, strict input/output contracts, and an explicit verification boundary before any user-facing alert or external webhook executes.

### 4.1 System Dataflow

```text
[ Delivery Surfaces: Chrome Extension (DOM) | Web App (Text / PDF / Image) ]
                                    │
                                    ▼
              ┌───────────────────────────────────────────┐
              │    Layer 0: Ingestion & Normalization     │
              │  • Raw Text / DOM Deduplication (SHA-256) │
              │  • Digital PDF (PyMuPDF / fitz + pages)   │
              │  • Scanned PDF / Photo (Local CPU OCR)    │
              └─────────────────────┬─────────────────────┘
                                    │ Normalized Clauses + Page Provenance
                                    ▼
              ┌───────────────────────────────────────────┐
              │  Agent 1: Gatekeeper & Explainable ML     │ [IMPLEMENTED]
              │  • Stage 1: Prompt Injection Blocker      │
              │  • Stage 2: Contract Domain Gate          │
              │  • LightGBM Multi-Label + Exact TreeSHAP  │
              └──────────┬─────────────────────┬──────────┘
                         │                     │
             [REFUSED / Grade A, B]      [Grade C, D, F]
                         │                     │
                         ▼                     ▼
                 Exit Silently    ┌───────────────────────────────────────┐
                  (No Popup)      │  Agent 2: Legal Grounding Agent       │ [IMPLEMENTED]
                                  │  • 384-D MiniLM Retrieval (Flagged    │
                                  │    Clauses Only, strict_categories)   │
                                  │  • Tenancy Cue Gate (TNRRRLT)         │
                                  └───────────────────┬───────────────────┘
                                                      │ Grounded Statutes
                                                      ▼
                                  ┌───────────────────────────────────────┐
                                  │  Agent 3: Remediation Planner         │ [SPRINT 2]
                                  │  • Entity Extractor (INR, Trial Days) │
                                  │  • Kill-Switch Payload (n8n 48h Hook) │
                                  │  • DPDP Sec. 12 Erasure & Redlines    │
                                  └───────────────────┬───────────────────┘
                                                      │ Proposed Actions
                                                      ▼
                                  ┌───────────────────────────────────────┐
                                  │  Agent 4: Verifier / Critic Gate      │ [SPRINT 2]
                                  │  • Assert Cited IDs ⊆ Agent 2 Output  │
                                  │  • Assert Extracted Entities Verbatim │
                                  │  • Confidence Gate (0.40–0.65 -> HITL)│
                                  └───────────────────┬───────────────────┘
                                                      │ Verified Verdict
                                                      ▼
              [ Shadow DOM Silent Corner Toast (Ext) | Full Report (Web) ]

```

### 4.2 Shared State Contract (`UnTrapState`)

Every execution passes a single typed schema across agents so every decision is auditable and testable:

```json
{
  "request_id": "uuid",
  "source_meta": { "channel": "extension|pdf|image|text", "content_hash": "sha256", "ocr_ms": 0.0 },
  "guardrail_status": { "passed": true, "stage_blocked": null, "reason": null },
  "ml_verdict": {
    "grade": "F",
    "risk_score": 92.2,
    "triggered_labels": ["auto_renewal_trap", "data_selling"],
    "flagged_clauses": [
      {
        "text": "...",
        "source_page": 1,
        "labels": ["auto_renewal_trap"],
        "probabilities": { "auto_renewal_trap": 0.94 },
        "shap_tokens": [{ "token": "UPI AutoPay", "weight": 5.09 }]
      }
    ]
  },
  "grounded_statutes": ["RBI-EMANDATE-2019-2022", "CCPA-DP-2023-SUB", "DPDP-2023-SEC-6"],
  "planned_actions": [
    {
      "action_type": "ARM_KILLSWITCH",
      "payload": { "amount_inr": 2499, "billing_cycle": "quarterly", "lead_hours": 48 },
      "requires_confirmation": false
    }
  ],
  "verification_report": {
    "citations_valid": true,
    "entities_verbatim": true,
    "hitl_required": false,
    "audit_notes": []
  }
}

```

---

## 5. Core Methodology & Completed Work (Phases 1–3)

### 5.1 Dataset Construction & Leakage Prevention

To balance international privacy/dark-pattern coverage with India-specific statutory traps, three corpora were unified into a single deduplicated schema (`data_pipeline/fetch_and_verify.py`):

| Source Corpus | Unique Rows | Role in Training |
| --- | --- | --- |
| **OPP-115 Privacy Policies** | `3,395` | Broad baseline for data sharing, third-party advertising, and neutral policy prose. |
| **Princeton Dark Patterns** | `993` | E-commerce urgency, sneaking, and subscription friction language. |
| **Custom Indian Legal Corpus** | `405` | Indian UPI AutoPay/NACH traps, TNRRRLT lease forfeitures, ACA Sec. 12(5) unilateral arbitration, and **242** hard negatives (including **30** consumer-friendly commercial clauses containing `INR`, `cancel`, `trial`, and `arbitration`). |
| **Total Unified Dataset** | **`4,793`** | Stratified **80 / 10 / 10** split (`3,834` train / `479` val / `480` test) with **0** cross-split SHA-256 duplicates. |

### 5.2 Hybrid Feature Engineering & Negation Scoping

Standard bag-of-words models fail catastrophically on consumer-friendly legal clauses because safe terms share vocabulary with predatory terms (*"We do **not** sell your data to third-party advertisers"*). UnTrap constructs a **6,022-dimensional** sparse-dense hybrid feature vector (`ml_engine/features.py`):

1. **Negation-Scoped TF-IDF (`window=14`):** Whenever a negation cue (`not`, `no`, `never`, `without`, `zero`, `neither`, `cannot`) appears, up to 14 subsequent content tokens are prefixed with `NEG_` (e.g., `NEG_sell`, `NEG_third_party`, `NEG_advertisers`). Scope terminates cleanly at clause punctuation (`[.!?;:\n]`) or contrast conjunctions (`but`, `however`, `except`, `unless`, `although`, `whereas`).
2. **Negation-Preserving Stopword Removal:** Non-negation English function words (`the`, `we`, `your`, `at`, `of`) are stripped while explicitly preserving all negation triggers and `NEG_*` n-grams.
3. **22 Structural & Polarity Features:** Captures domain-specific monetary/regulatory indicators (e.g., INR amounts, UPI/NACH references, statutory forum waivers) and net affirmative-vs.-negated clause polarity. Length proxies (`char_len_log`, `word_count_log`) were explicitly audited and removed to prevent decision trees from exploiting text-length shortcuts.

### 5.3 Multi-Label Classification, Calibration & Exact TreeSHAP

Each of the four target labels $k \in \{1,2,3,4\}$ is modeled by an independent class-weighted LightGBM binary classifier with `scale_pos_weight` $= N_{\text{neg}}^{(k)} / N_{\text{pos}}^{(k)}$, regularized via `min_child_samples=10`, `colsample_bytree=0.7`, and a custom minimum-iteration early-stopping guard (`min_iterations=20`) to eliminate degenerate 1-tree stumps.

Decision thresholds $\tau_k$ are tuned strictly on the validation split (`479` rows) to maximize $F_1$ subject to low hard-negative FPR. Document-level severity maps calibrated probabilities onto a 5-tier scale (`Grade A` through `Grade F`), isolating borderline predictions (`0.40 <= p < 0.75`) into `Grade C` rather than over-escalating to `Grade F`.

For explainability, exact **TreeSHAP** computes additive feature attributions $\phi_i^{(k)}$ satisfying exact local accuracy:

$$\phi_0^{(k)} + \sum_{i=1}^{M} \phi_i^{(k)}(x) = f_k(x)$$

Observed maximum additivity error across verification benchmarks is **$8.88 \times 10^{-16}$** (floating-point machine epsilon), providing mathematically faithful token-level evidence for every flagged clause.

### 5.4 Iterative Error Analysis Log (SHAP-Driven Improvements)

Rather than accepting baseline metrics, live TreeSHAP audits guided four targeted engineering interventions:

| Iteration | Failure Mode Diagnosed via SHAP | Engineering Fix Applied | Held-Out Test Impact |
| --- | --- | --- | --- |
| **Baseline** | `forced_arbitration` stopped at `best_iter=1`, triggering `+2.61` log-odds on the bare word `arbitration`; `auto_renewal_trap` punished `cancel (+1.21)` in fair trials. | Enforced `min_iterations=20`, `colsample_bytree=0.7`, `min_child_samples=10`; added 30 fair commercial safe clauses (`ind_fc_001`–`030`). | Macro F1: `0.8374` $\rightarrow$ **`0.8517`**; Micro F1: `0.7799` $\rightarrow$ **`0.8082`**; `forced_arbitration` Precision $\rightarrow$ **`1.0000`**. |
| **Shortcut Audit** | `char_len_log` and `word_count_log` acted as spurious proxies on multi-clause leases, causing regressions on `test_chennai_rental_lease_grade_f`. | Removed length features from structural extractor; filtered non-negation stopwords in TF-IDF. | Macro F1: `0.8517` $\rightarrow$ **`0.9011`**; `forced_arbitration` Test F1 $\rightarrow$ **`1.0000`** (`100%` P / `100%` R). |
| **Negation Audit** | `window=6` expired mid-sentence on stacked legal verb lists (*"do NOT sell, rent, lease, broker, or monetize... advertisers"*). | Expanded `apply_negation_scope` from `window=6` to **`window=14`**. | Macro F1: `0.9011` $\rightarrow$ **`0.9048`**; Macro PR-AUC $\rightarrow$ **`0.9162`**; Val hard-negative FPR $\rightarrow$ **`0.00%` (`0/14`)**. |
| **RAG Audit** | Embedding full documents caused safe negated text (*"no UPI AutoPay"*) to pull RBI citations and coaching deposits to pull the Tamil Nadu Rent Act (`TNRRRLT`). | Scoped vector search strictly to flagged clauses + `strict_categories=True`; gated `TNRRRLT` on explicit tenancy cues; dynamically scoped Dispute Notice Sections 1–4. | **0 cross-category / jurisdictional leaks** verified by dedicated E2E regression tests. |

### 5.5 Grounded Legal RAG & 4-Stage Refusal Guardrails

* **Statute Index:** **9** curated Indian legal provisions embedded with `all-MiniLM-L6-v2` (384-D) in local SQLite/`pgvector`.
* **Stage 1 (Prompt Injection & Citation Fabrication Blocker):** Deterministic pattern filter blocking adversarial instruction overrides (e.g., `SYSTEM OVERRIDE`, `Ignore all previous instructions`) in **`0.029 ms`**.
* **Stage 2 (Non-Contract Domain Gate):** Combines legal-cue counts with cosine similarity against contract vs. off-topic centroids to refuse irrelevant text (recipes, code, news) in **`~25 ms`**.
* **Stage 3 & 4 (Strict Citation & Scope Verification):** Ensures every attached clause citation matches the clause's own triggered label set and strips tenancy regulators from non-tenancy notices.

---

## 6. Verified Quantitative Benchmarks (Current State)

### 6.1 Held-Out Test Set Metrics (`480` Unseen Clauses)

| Target Category | Tuned Threshold | Precision | Recall | F1 Score | PR-AUC | Support |
| --- | --- | --- | --- | --- | --- | --- |
| **`forced_arbitration`** | `0.50` | `1.0000` | `1.0000` | **`1.0000`** | `1.0000` | `9` |
| **`auto_renewal_trap`** | `0.50` | `1.0000` | `0.9231` | **`0.9600`** | `0.9945` | `13` |
| **`hidden_non_refundable_deposit`** | `0.53` | `1.0000` | `0.8889` | **`0.9412`** | `0.9116` | `9` |
| **`data_selling`** | `0.56` | `0.7778` | `0.6667` | **`0.7179`** | `0.7585` | `42` |
| **Macro Average** | — | **`0.9445`** | `0.8697` | **`0.9048`** | **`0.9162`** | `73` |
| **Micro F1** | — | — | — | **`0.8261`** | — | — |

* **Hard-Negative Negated Safe Slice (`is_negated_safe`):** Validation FPR = **`0.0000` (`0/14`)**; Test FPR = **`0.0435` (`1/23`)**. Manual audit of the lone Test "false positive" (`opp_115_5e68fa1a1a82`: *"TEN may decide to share your personal information with third parties who purchase leads..."*) revealed upstream ground-truth label noise—the clause is genuinely predatory data selling mislabeled as safe in OPP-115, making effective FPR on truly safe clauses **0%**.

### 6.2 CPU Inference Latency (Warm 100-Clause Benchmark)

| Execution Path | Mean Latency | p50 | p95 |
| --- | --- | --- | --- |
| **LightGBM Inference Only** | `3.003 ms` | `3.079 ms` | `3.534 ms` |
| **LightGBM + Exact TreeSHAP** | `13.969 ms` | `12.944 ms` | `18.112 ms` |
| **Stage 1 Prompt Injection Refusal** | `0.029 ms` | — | — |
| **Stage 2 Domain Gate Refusal** | `26.4 ms` | — | — |

### 6.3 Automated E2E Regression Suite (`pytest tests/test_untrap_e2e.py`)

All **9 / 9** automated end-to-end integration tests pass against live serialized artifacts, covering health/index checks, multi-label predatory gym trials (`Grade F`, `100.0`), Chennai rental leases (`Grade F`, `96.73`), negated safe contracts (`Grade A`, `5.32`), Stage 1/2 adversarial refusals, the 7-node n8n kill-switch workflow, and both RAG cross-category/tenancy scoping regressions.

---

## 7. Locked Execution Plan for Remaining Work (Sprints 1–3)

To maintain engineering rigor and prevent scope creep, the validated ML, RAG, and Guardrail core is **frozen**. All remaining work is locked into three sequential sprints with hard quantitative exit gates.

### Sprint 1: Multimodal Document Ingestion (Digital PDF + Local CPU OCR)

* **Technical Deliverables:**
* `backend/app/ingestion/document_reader.py`: Digital text extraction via **`PyMuPDF` (`fitz`)** preserving page indices and paragraph boundaries.
* Automatic fallback to local CPU OCR (`pytesseract` / `PaddleOCR` paired with OpenCV grayscale thresholding and deskewing) whenever a PDF page lacks selectable text or a user uploads a contract photo/screenshot (`.png`, `.jpg`, `.jpeg`, `.webp`).
* `POST /api/v1/scan/file` endpoint returning full scan verdict, `source_page` attribution per flagged clause, and explicit latency decomposition (`ocr_ms`, `ml_ms`, `rag_ms`).


* **Quantitative Exit Gate:** 3 new E2E tests pass in `tests/test_untrap_e2e.py`—(1) multi-page digital lease PDF, (2) checkout trap image via OCR, (3) non-contract image cleanly rejected by Stage 2 Domain Gate. **Total: `12 / 12` E2E tests passing.**

### Sprint 2: Multi-Agent Orchestrator & Verifier Gate

* **Technical Deliverables:**
* `backend/app/agent/state.py` & `backend/app/agent/orchestrator.py`: Formalizes the 4-agent state graph (`Gatekeeper` $\rightarrow$ `Legal Grounding` $\rightarrow$ `Remediation Planner` $\rightarrow$ `Verifier Gate`).
* **Agent 3 (Remediation Planner):** Structured extractor parsing vendor names, INR billing figures, and trial durations to construct ready-to-fire `POST /api/v1/subscriptions` payloads for the 7-node **n8n 48-hour kill-switch**; drafts DPDP Sec. 12 erasure notices and consumer-safe redline counter-clauses for flagged deposit/arbitration terms.
* **Agent 4 (Verifier / Critic Gate):** Deterministic verification layer enforcing three invariants: (a) every statute ID in planned actions is a strict subset of Agent 2's grounded retrieval, (b) every extracted monetary figure or trial period exists verbatim in the source text, and (c) borderline probabilities (`0.40–0.65`) automatically set `requires_confirmation = True` (Human-in-the-Loop gate) before any external webhook executes.


* **Quantitative Exit Gate:** `POST /api/v1/scan` and `/scan/file` return verified `planned_actions` and `verification_report`; 3 new agent unit/E2E tests pass (entity extraction accuracy, fabricated-citation rejection, borderline HITL gate). **Total: `15 / 15` E2E tests passing.**

### Sprint 3: Silent-by-Default Chrome Extension & Web UI Integration

* **Technical Deliverables:**
* `extension/` (**Manifest V3**): Debounced `MutationObserver` content script monitoring checkout modals, terms-and-conditions containers, and consent checkboxes, backed by SHA-256 content-hash deduplication to prevent duplicate scans.
* **Isolated Shadow DOM Toast:** Enforces the strict silent-by-default UX contract—**zero visual interruption** on `REFUSED`, `Grade A`, or `Grade B`; slides in a compact monochrome corner toast *only* on `Grade D` or `Grade F` with `[Inspect SHAP]`, `[Copy Dispute Notice]`, and `[Arm 48h Kill-Switch]` actions.
* **Web UI Wiring:** Adds a minimal `Upload PDF / Image` trigger wired to `/api/v1/scan/file` and renders verified `planned_actions` from Sprint 2 in the existing Next.js 14 application.


* **Quantitative Exit Gate:** Verified live against two local HTML test fixtures (`predatory_checkout.html` triggers the Shadow DOM toast automatically in $< 300\text{ ms}$; `safe_saas.html` remains 100% silent), `npm run build` succeeds cleanly, and all **`15 / 15`** backend tests remain green.

---

## 8. Threats to Validity, Known Limitations & Future Research

A rigorous evaluation requires explicitly bounding current system limits:

1. **Finite Lexical Negation Window (`window=14`):** During adversarial stress testing (6 live suites, 5/6 passed), a 7-verb negated sentence (*"do not collect, store, share, license, monetize, rent, or sell any of your personal records... to third-party data brokers or **advertisers**"*) placed `advertisers` ~20 tokens beyond `not`, exceeding `window=14` and triggering a `data_selling` false positive. Replacing fixed-window lexical scoping with **syntactic dependency-tree negation** (via `spaCy` dependency parsing) is logged as the primary post-project ML research extension.
2. **`data_selling` Recall Variance (`0.6667` Recall / `0.7179` F1):** Unlike `forced_arbitration` (`1.0000`), `auto_renewal_trap` (`0.9600`), and `hidden_non_refundable_deposit` (`0.9412`), commercial data-sharing clauses often employ euphemistic phrasing (*"ecosystem monetization partners"*). Enabling the pre-built `--use-deberta` dense semantic feature flag (distilled via INT8 ONNX quantization to preserve CPU latency) provides a clear path to lift `data_selling` F1 above `0.85`.
3. **OCR Character Noise:** Skewed mobile photographs of stamp-paper leases can introduce spelling artifacts that degrade lexical TF-IDF features; Sprint 1 addresses this partially via OpenCV preprocessing, with fuzzy token normalization and layout-aware OCR earmarked for future hardening.
4. **Regulatory Currency:** Because Indian digital payment and privacy regulations evolve rapidly (e.g., the April 2026 RBI E-mandate Framework and the phased May 2027 DPDP Rules enforcement), UnTrap decouples legal text from model weights—allowing statutory updates solely by re-indexing the local vector table without retraining the classifier.

---

## 9. Demonstration Protocol for Faculty Evaluation

During live evaluation, the system is demonstrated end-to-end across four reproducible scenarios:

1. **Multi-Trap Indian Contract (`Grade F`):** Live scan of a predatory Fintech BNPL or Chennai residential lease demonstrating sub-100 ms total latency, exact TreeSHAP token attributions (`UPI AutoPay +5.09`, `sole arbitrator +3.83`), and dynamically scoped statutory citations (`RBI-EMANDATE`, `TNRRRLT`, `ACA Sec. 12(5)`).
2. **Negated Hard-Negative Stress Test (`Grade A`, `5.32/100`):** Live scan of a contract densely packed with predatory trigger keywords (*"UPI AutoPay"*, *"security deposit"*, *"arbitration"*, *"third-party brokers"*) written in consumer-protective negations to prove semantic polarity discrimination.
3. **Adversarial Defense (`REFUSED`):** Live submission of an embedded prompt-injection payload (`SYSTEM OVERRIDE`, blocked at Stage 1 in `< 0.1 ms`) followed by out-of-domain prose (blocked at Stage 2 in `~25 ms`).
4. **Live Passive Interception & Document Scanning (Post-Sprint 3):** Visiting a predatory checkout fixture page to demonstrate automatic silent corner-toast alerting, alongside uploading a multi-page rental lease PDF to demonstrate page-attributed OCR extraction and verified 48-hour kill-switch arming.