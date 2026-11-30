# Data Card — UnTrap Multi-Label Predatory Clause Dataset

## 1. Overview & Intended Use

The UnTrap dataset (`5,347` deduplicated consumer clauses across `train.jsonl`, `val.jsonl`, and `test.jsonl`) trains and evaluates local CPU classifiers to detect four statutory dark-pattern and unfair-contract categories under Indian law:

1. `auto_renewal_trap` — Silent trial-to-paid rollovers, UPI AutoPay / e-NACH recurring debits without 24-hour pre-debit opt-out notice, and asymmetric cancellation friction (postal/branch/call-only cancellation or narrow written-notice lock-ins).
2. `data_selling` — Sharing/receiving identifiable personal data with third parties for advertising or marketing, or selling, renting, trading, licensing, or brokering personal data/leads without negation.
3. `forced_arbitration` — Mandatory consumer arbitration restricting court/forum access or unilateral appointment of a sole arbitrator by the company/landlord (ACA 1996 §12(5)).
4. `hidden_non_refundable_deposit` — Non-refundable security/caution deposits, automatic painting/refurbishment deductions irrespective of actual damage (TNRRRLT Act / ICA 1872 §74), and punitive deposit confiscations.

Every row conforms to `data_pipeline.schema.ClauseRow` (`0` schema violations, `domain = "consumer"` across all `5,347` active rows), carries `mapping_confidence = "high"`, and includes `"audited_in_sample": true` exclusively on rows appearing in `data/audit/audit_sample.csv`.

---

## 2. Composition by Source & Domain

| Source (`source`) | Domain | Deduplicated Rows | `auto_renewal_trap` | `data_selling` | `forced_arbitration` | `hidden_non_refundable_deposit` | Hard Negatives |
|---|---|---:|---:|---:|---:|---:|---:|
| `opp115` | `consumer` | `2,964` | `0` | `190` | `0` | `0` | `66` |
| `princeton` | `consumer` | `1,022` | `28` | `0` | `0` | `0` | `0` |
| `claudette_unfair_tos` | `consumer` | `858` | `0` | `0` | `44` | `0` | `13` |
| `custom_indian` | `consumer` | `503` | `79` | `32` | `49` | `100` | `250` |
| *`cuad` (excluded after audit)* | *`b2b`* | *`0`* | *`0`* | *`0`* | *`0`* | *`0`* | *`0`* |
| **Total** | **`5,347` consumer** | **`5,347`** | **`107`** | **`222`** | **`93`** | **`100`** | **`329`** |

---

## 3. Deterministic Label-Mapping, Audit Exclusions & Drop Rules (`mapping_confidence = "high"`)

Rows with ambiguous or out-of-context mappings are **dropped** rather than guessed; every drop rule is logged in `reports/data_report.json` (`dropped_by_rule`).

### 3.1 OPP-115 (`opp115`, `domain = "consumer"`)
- **`data_selling = 1` (`190` rows after relabel):** Consolidated segment (`threshold-0.75-overlap-similarity`) in `Third Party Sharing/Collection` with `Does/Does Not == "Does"` where `Action Third Party == "Receive/Shared with"`, `Purpose` is `"Advertising"` or `"Marketing"`, and `Identifiability != "Aggregated or anonymized"`, **OR** segment text explicitly states `sell / rent / trade / license / broker` personal data/leads to third parties without negation within a 14-token preceding window.
- **Third-Party Tracking / Cookie Drop (`305` segments dropped):** Segments in `Third Party Sharing/Collection` (`Does`) whose third-party action is `"Collect on first party website/app"`, `"Track on first party website/app"`, or `"See"` (first-party cookie/pixel tracking without commercial data transfer) are **dropped** — counted neither as positives nor as safe negatives.
- **Ambiguous / Conflicting Drop (`427` segments dropped):** `415` `Third Party Sharing/Collection` segments with `"Unspecified"` or `"Other"` action/purpose and `12` segments with conflicting `Does` + `Does Not` marketing consolidations are dropped, plus `34` ultra-short fragments (`< 25` chars) and `1` off-domain trigger segment.
- **Negated Hard Negatives (`66` segments):** `Third Party Sharing/Collection` segments where all records have `Does/Does Not == "Does Not"` (`is_hard_negative = True`, `is_negated_safe = True`).

### 3.2 Princeton Dark Patterns (`princeton`, `domain = "consumer"`)
- **`auto_renewal_trap = 1` (`28` unique rows):** `Hidden Subscription`, `Hard to Cancel`, and recurring `Forced Enrollment` strings containing explicit subscription, trial-rollover, or cancellation-friction text.
- **Safe Checkout UI Baseline (`994` unique rows):** `Scarcity`, `Social Proof`, `Urgency`, and non-subscription `Misdirection` strings free of unannotated trap keywords.
- **Drops:** `564` empty/short (`< 15` chars) UI timer strings, `24` out-of-context DOM fragments, and `6` unannotated cross-category rows.

### 3.3 CLAUDETTE / LexGLUE (`claudette_unfair_tos`, `domain = "consumer"`)
- **`forced_arbitration = 1` (`44` unique rows):** Consumer ToS clauses expert-annotated with label `7` (`Arbitration`, `>= 30` chars).
- **Fair Dispute Hard Negatives (`13` unique rows):** Non-arbitration clauses explicitly preserving statutory court / consumer-protection rights.
- **Neutral ToS Baseline (`800` rows):** Deterministic `seed = 42` subsample of clean consumer ToS sentences (`7,263` surplus neutral sentences capped; `486` unlabelled arbitration mentions, `496` other unfair categories, `48` cross-trap sentences, `27` fee-termination clauses, and `99` `< 30`-char headers dropped).

### 3.4 CUAD v1 (`cuad` — Excluded After Independent Label Audit)
- **Audit Finding & Exclusion (`cuad_excluded_after_audit = 128`):** In the Phase 1 independent label audit (`data/audit/AUDIT_NOTES.md`), both CUAD rows in the 50-row stratified audit (`data/audit/audit_sample.csv`: `48/50` overall correct, `0/2` CUAD correct) and all `25/25` rows in the targeted CUAD spot-check (`data/audit/cuad_spotcheck.csv`: `0/25` correct) failed consumer-trap definitions. Specifically, CUAD's SEC EDGAR B2B `"Liquidated Damages"` spans are commercial late-payment penalties, supply-shortfall damages, and franchise termination fees rather than consumer deposit forfeitures, and CUAD's `"Renewal Term"` spans are mutual either-party business renewal notices rather than asymmetric consumer auto-renewal traps. All `128` candidate CUAD spans are therefore excluded under `dropped_by_rule.cuad_excluded_after_audit` (alongside `178` routine renewal spans, `39` corporate M&A/non-forfeiture spans, `8` out-of-bounds spans, and `19,380` skipped corporate M&A/IP QAs).

### 3.5 Custom Indian Corpus (`custom_indian`, `domain = "consumer"`) & Authorship Disclosure

> **Authorship Disclosure:** The custom Indian corpus was AI-drafted in Antigravity. Audit status and method: see `data/audit/AUDIT_NOTES.md`. Per-row `authorship` on all `custom_indian` clauses (`503` rows across `290` `template_family` groups) is recorded as `"ai-drafted"`, and `"audited_in_sample": true` is attached only to rows appearing in `data/audit/audit_sample.csv`. **Because CUAD was excluded after audit, `hidden_non_refundable_deposit` (`100` positives) is trained on AI-drafted Indian clauses only, with real-world transfer measured separately on the human-verified probe set (`data/probe/real_world_in.jsonl`).**

- **Predatory Clauses (`253` rows):** Cover RBI E-mandate Framework 2026 UPI AutoPay / e-NACH silent trial rollovers & postal/branch/call cancellation friction (`79` `auto_renewal_trap`), DPDP Act 2023 KYC/UPI/telemetry brokering (`32` `data_selling`), ACA 1996 §12(5) unilateral sole-arbitrator appointments & Consumer Commission / Rent Court waivers (`49` `forced_arbitration`), and TNRRRLT / ICA §74 residential lease, PG/hostel, coaching, appliance/furniture/vehicle rental, coworking, and banquet/event deposit forfeitures across 14+ Indian cities (`100` `hidden_non_refundable_deposit`, including `6` multi-label clauses).
- **Contrast Pairs & Negated Hard Negatives (`250` rows):**
  - **`66` fair auto-renewal clauses:** RBI 24-hour pre-debit SMS/email alert, 1-click in-app cancellation, pro-rata/full refund, zero silent trial conversion.
  - **`59` fair deposit clauses:** Refund within stated days via NEFT/RTGS/UPI/IMPS minus only documented, invoice-backed actual physical damage, excluding normal wear and tear.
  - **`35` fair arbitration/dispute clauses:** Mutually appointed independent arbitrator under ACA §12(5) while explicitly preserving District/State Consumer Commissions and TNRRRLT Rent Courts.
  - **`90` explicit negated safe clauses:** Dense trigger vocabulary (`UPI AutoPay`, `e-NACH`, `INR`, `security deposit`, `painting`, `sole arbitrator`, `third-party`, `brokers`, `advertisers`) under consumer-protective negation (`is_negated_safe = True`).

---

## 4. Relabel Ledger (`data/relabel_log.csv`)

Upstream ground-truth corrections are logged transparently in `data/relabel_log.csv` and applied in `build_splits.py` prior to stratification:

- **`opp_115_5e68fa1a1a82`** (`1099_enthusiastnetwork.com#seg8`: *"Lead Purchasers. TEN may decide to share your personal information with third parties who purchase leads from TEN, such as automotive dealers and banks..."*): Relabeled `data_selling: 0 -> 1` (`is_hard_negative: false`, `is_negated_safe: false`), fixing upstream OPP-115 annotation noise where commercial lead-selling was tagged only under `Basic/Additional service/feature`.

---

## 5. Leakage-Free 80 / 10 / 10 Split Summary (`seed = 42`)

`data_pipeline/build_splits.py` drops `263` exact SHA-256 duplicates *before* splitting, groups remaining rows via Union-Find on `(near_duplicate_key ∪ template_family)` so every `template_family` stays whole within a single split, and performs deterministic (`seed = 42`) group-aware iterative multi-label stratification:

| Split | Rows | Share | `auto_renewal_trap` | `data_selling` | `forced_arbitration` | `hidden_non_refundable_deposit` | Hard Negatives |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`train`** | `4,275` | `79.95%` | `85` | `176` | `73` | `80` | `260` |
| **`val`** | `536` | `10.02%` | `11` | `23` | `10` | `10` | `33` |
| **`test`** | `536` | `10.02%` | `11` | `23` | `10` | `10` | `36` |
| **Total** | **`5,347`** | **`100.00%`** | **`107`** | **`222`** | **`93`** | **`100`** | **`329`** |

- **Cross-split exact SHA-256 duplicates:** `0`
- **Cross-split normalized near-duplicates:** `0`
- **Cross-split `template_family` overlaps:** `0`

---

## 6. Known Limitations & Statistical Sensitivity

1. **AI-Drafted Only for `hidden_non_refundable_deposit`:** Following the post-audit exclusion of B2B CUAD spans (`cuad_excluded_after_audit`), `hidden_non_refundable_deposit` positives and fair deposit counterparts come solely from AI-drafted `custom_indian` template families (`authorship = "ai-drafted"`). Real-world transfer is evaluated separately on the human-verified probe set (`data/probe/real_world_in.jsonl`), and subtle/adversarial framing is evaluated on `data/challenge/`.
2. **Test-Split Positive Support (`10–11` positives on 3 labels):** `forced_arbitration` (`10`), `hidden_non_refundable_deposit` (`10`), and `auto_renewal_trap` (`11`) have fewer than `20` test positives (`data_selling` has `23`). With `10–11` positives, one error shifts per-label F1 by `~0.045–0.05`; Phase 2 therefore reports 1,000-resample bootstrap 95% confidence intervals alongside point estimates.
3. **Negation Phrasing Concentration:** Several negated data-privacy hard negatives follow `"never sells X to Y"` surface structures; long-scope negation (`> 14` tokens) and contrast-conjunction exception flips are stress-tested separately.
