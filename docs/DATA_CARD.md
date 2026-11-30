# Data Card — UnTrap Multi-Label Predatory Clause Dataset

## 1. Overview & Intended Use

The UnTrap dataset (`5,340` deduplicated clauses across `train.jsonl`, `val.jsonl`, and `test.jsonl`) trains and evaluates local CPU classifiers to detect four statutory dark-pattern and unfair-contract categories under Indian law:

1. `auto_renewal_trap` — Silent trial-to-paid rollovers, UPI AutoPay / e-NACH recurring debits without 24-hour pre-debit opt-out notice, and asymmetric cancellation friction (`>= 30`-day written notice lock-ins, postal/branch/call-only cancellation).
2. `data_selling` — Sharing/receiving identifiable personal data with third parties for advertising or marketing, or selling, renting, trading, licensing, or brokering personal data/leads without negation.
3. `forced_arbitration` — Mandatory consumer arbitration restricting court/forum access or unilateral appointment of a sole arbitrator by the company/landlord (ACA 1996 §12(5)).
4. `hidden_non_refundable_deposit` — Non-refundable security/caution deposits, automatic painting/refurbishment deductions irrespective of actual damage (TNRRRLT Act / ICA 1872 §74), and fixed termination forfeitures.

Every row conforms to `data_pipeline.schema.ClauseRow` (`0` schema violations) and carries an explicit `domain` tag (`"consumer"` vs. `"b2b"`), `mapping_confidence`, and SHA-256 content hash.

---

## 2. Composition by Source & Domain

| Source (`source`) | Domain | Deduplicated Rows | `auto_renewal_trap` | `data_selling` | `forced_arbitration` | `hidden_non_refundable_deposit` | Hard Negatives |
|---|---|---:|---:|---:|---:|---:|---:|
| `opp115` | `consumer` | `2,964` | `0` | `190` | `0` | `0` | `66` |
| `princeton` | `consumer` | `1,022` | `28` | `0` | `0` | `0` | `0` |
| `claudette_unfair_tos` | `consumer` | `858` | `0` | `0` | `44` | `0` | `13` |
| `cuad` | `b2b` | `128` | `48` | `0` | `0` | `80` | `0` |
| `custom_indian` | `consumer` | `368` | `43` | `32` | `49` | `46` | `205` |
| **Total** | **`5,212` consumer / `128` b2b** | **`5,340`** | **`119`** | **`222`** | **`93`** | **`126`** | **`284`** |

---

## 3. Deterministic Label-Mapping & Drop Rules (`mapping_confidence = "high"`)

Rows with ambiguous or out-of-context mappings are **dropped** rather than guessed; every drop rule is logged in `reports/data_report.json` (`dropped_by_rule`).

### 3.1 OPP-115 (`opp115`, `domain = "consumer"`)
- **`data_selling = 1`:** Consolidated segment (`threshold-0.75-overlap-similarity`) in `Third Party Sharing/Collection` with `Does/Does Not == "Does"` where `Action Third Party == "Receive/Shared with"`, `Purpose` is `"Advertising"` or `"Marketing"`, and `Identifiability != "Aggregated or anonymized"`, **OR** segment text explicitly states `sell / rent / trade / license / broker` personal data/leads to third parties without negation within a 14-token preceding window.
- **Third-Party Tracking / Cookie Drop (`305` segments dropped):** Segments in `Third Party Sharing/Collection` (`Does`) whose third-party action is `"Collect on first party website/app"`, `"Track on first party website/app"`, or `"See"` (first-party cookie/pixel tracking without commercial data transfer) are **dropped** — counted neither as positives nor as safe negatives.
- **Ambiguous / Conflicting Drop (`427` segments dropped):** `415` `Third Party Sharing/Collection` segments with `"Unspecified"` or `"Other"` action/purpose and `12` segments with conflicting `Does` + `Does Not` marketing consolidations are dropped, plus `34` ultra-short fragments (`< 25` chars) and `1` off-domain trigger segment.
- **Negated Hard Negatives (`66` segments):** `Third Party Sharing/Collection` segments where all records have `Does/Does Not == "Does Not"` (`is_hard_negative = True`, `is_negated_safe = True`).

### 3.2 Princeton Dark Patterns (`princeton`, `domain = "consumer"`)
- **`auto_renewal_trap = 1` (`28` unique rows):** `Hidden Subscription`, `Hard to Cancel`, and recurring `Forced Enrollment` strings containing explicit subscription, trial-rollover, or cancellation-friction text.
- **Safe Checkout UI Baseline (`994` unique rows):** `Scarcity`, `Social Proof`, `Urgency`, and non-subscription `Misdirection` strings free of unannotated trap keywords.
- **Drops:** `564` empty/short (`< 15` chars) UI timer strings, `24` out-of-context DOM fragments (e.g., bare cart subtotals or isolated `"no commitment"` text), and `6` unannotated cross-category rows.

### 3.3 CLAUDETTE / LexGLUE (`claudette_unfair_tos`, `domain = "consumer"`)
- **`forced_arbitration = 1` (`44` unique rows):** Consumer ToS clauses expert-annotated with label `7` (`Arbitration`, `>= 30` chars).
- **Fair Dispute Hard Negatives (`13` unique rows):** Non-arbitration clauses explicitly preserving statutory court / consumer-protection rights.
- **Neutral ToS Baseline (`800` rows):** Deterministic `seed = 42` subsample of clean consumer ToS sentences (`7,263` surplus neutral sentences capped; `486` unlabelled arbitration mentions, `496` other unfair categories, `48` cross-trap sentences, `27` fee-termination clauses, and `99` `< 30`-char headers dropped).

### 3.4 CUAD v1 (`cuad`, `domain = "b2b"`)
- **Explicit B2B Tagging:** Every CUAD clause carries `domain = "b2b"` because CUAD originates from SEC EDGAR commercial contracts.
- **`auto_renewal_trap = 1` (`48` spans):** `Renewal Term` and `Notice Period To Terminate Renewal` spans that mandate automatic renewal **AND** require prior written notice of **`>= 30` days** (or explicit asymmetric cancellation friction such as certified mail or narrow notice windows). **`178` routine renewal spans** lacking `>= 30`-day written notice lock-in or friction were dropped (`cuad_routine_renewal_dropped`).
- **`hidden_non_refundable_deposit = 1` (`80` spans):** `Liquidated Damages` spans imposing non-refundable fees/deposits, deposit forfeiture, or fixed early-termination charges (`39` corporate M&A / non-forfeiture clauses and `8` out-of-bounds spans dropped; `19,380` QAs from the other 38 corporate M&A/IP categories skipped).

### 3.5 Custom Indian Corpus (`custom_indian`, `domain = "consumer"`) & Authorship Disclosure

> **Authorship Disclosure:** **AI-drafted in Antigravity; a stratified sample of 50 rows was hand-audited by Rahul (`data/audit/audit_sample.csv`, covering 31 `custom_indian` rows and 19 external rows), alongside a 25-row train-split CUAD spot-check (`data/audit/cuad_spotcheck.csv`).** Per-row `authorship` on `custom_indian` clauses (`368` rows across `245` `template_family` groups) is recorded as `"ai-drafted"`, and `"human_reviewed": true` is set exclusively on rows present in the audit files. Evaluation metrics on `custom_indian` rows measure generalization across unseen `template_family` phrasings of authored text rather than organically scraped contracts. To benchmark real-world transfer without training contamination, `data/probe/real_world_in.jsonl` (`source = "real_world_probe"`) is maintained separately and never used during training or threshold selection.

- **Predatory Clauses (`163` rows):** Cover RBI E-mandate Framework 2026 UPI AutoPay / e-NACH silent trial rollovers & Speed Post / branch cancellation friction (`43` `auto_renewal_trap`), DPDP Act 2023 KYC/UPI/telemetry brokering (`32` `data_selling`), ACA 1996 §12(5) unilateral sole-arbitrator appointments & Consumer Commission / Rent Court waivers (`49` `forced_arbitration`), and TNRRRLT / ICA §74 residential lease painting/refurbishment deposit forfeitures across Chennai, Bengaluru, Mumbai, Pune, Delhi/NCR, Hyderabad, and Kolkata (`46` `hidden_non_refundable_deposit`, including `6` multi-label clauses).
- **Contrast Pairs & Negated Hard Negatives (`205` rows):**
  - **`45` fair auto-renewal clauses:** RBI 24-hour pre-debit SMS/email alert, 1-click in-app cancellation, pro-rata/full refund, zero silent trial conversion.
  - **`35` fair deposit clauses:** Refund within stated days (5–15 days via NEFT/RTGS/UPI) minus only documented, invoice-backed actual physical damage, excluding normal wear and tear.
  - **`35` fair arbitration/dispute clauses:** Mutually appointed independent arbitrator under ACA §12(5) while explicitly preserving District/State Consumer Commissions and TNRRRLT Rent Courts.
  - **`90` explicit negated safe clauses:** Dense trigger vocabulary (`UPI AutoPay`, `e-NACH`, `INR`, `security deposit`, `painting`, `sole arbitrator`, `third-party`, `brokers`, `advertisers`) under consumer-protective negation (`is_negated_safe = True`).

---

## 4. Relabel Ledger (`data/relabel_log.csv`)

Upstream ground-truth corrections are logged transparently in `data/relabel_log.csv` and applied in `build_splits.py` prior to stratification:

- **`opp_115_5e68fa1a1a82`** (`1099_enthusiastnetwork.com#seg8`: *"Lead Purchasers. TEN may decide to share your personal information with third parties who purchase leads from TEN, such as automotive dealers and banks..."*): Relabeled `data_selling: 0 -> 1` (`is_hard_negative: false`, `is_negated_safe: false`), fixing upstream OPP-115 annotation noise where commercial lead-selling was tagged only under `Basic/Additional service/feature`.

---

## 5. Leakage-Free 80 / 10 / 10 Split Summary (`seed = 42`)

`data_pipeline/build_splits.py` drops `263` exact SHA-256 duplicates *before* splitting, groups remaining rows via Union-Find on `(near_duplicate_key ∪ template_family)`, and performs deterministic (`seed = 42`) group-aware iterative multi-label stratification:

| Split | Rows | Share | `auto_renewal_trap` | `data_selling` | `forced_arbitration` | `hidden_non_refundable_deposit` | Hard Negatives |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`train`** | `4,271` | `79.98%` | `95` | `176` | `73` | `100` | `224` |
| **`val`** | `535` | `10.02%` | `12` | `23` | `10` | `13` | `31` |
| **`test`** | `534` | `10.00%` | `12` | `23` | `10` | `13` | `29` |
| **Total** | **`5,340`** | **`100.00%`** | **`119`** | **`222`** | **`93`** | **`126`** | **`284`** |

- **Cross-split exact SHA-256 duplicates:** `0`
- **Cross-split normalized near-duplicates:** `0`
- **Cross-split `template_family` overlaps:** `0`

---

## 6. Known Limitations & Statistical Sensitivity

1. **Test-Split Positive Support (`10–13` positives on 3 labels):** Because genuine unfair clauses represent a minority (`~2–4%`) of real contracts and routine/ambiguous clauses were strictly dropped rather than padded synthetically, `forced_arbitration` (`10`), `auto_renewal_trap` (`12`), and `hidden_non_refundable_deposit` (`13`) have fewer than `20` test positives (`data_selling` has `23`). With `10–13` positives, a single false negative or false positive shifts per-label F1 by `~0.04–0.05`; Phase 2 therefore reports 1,000-resample bootstrap 95% confidence intervals alongside point estimates.
2. **Domain Mix (`2.4%` B2B from CUAD):** `128` rows originate from B2B commercial filings (`domain = "b2b"`), which use formal corporate drafting style compared to consumer checkout modals.
3. **Authored Indian Coverage:** All India-specific statutory clauses in `custom_indian` carry `authorship = "ai-drafted"` (with `"human_reviewed": true` only on rows sampled in `data/audit/audit_sample.csv`), necessitating ongoing additions to `data/probe/real_world_in.jsonl` for external validity.
