---
name: phase-1b-testsets
description: Phase 1b of UnTrap. Builds the hard evaluation sets — a 600+ item challenge suite of subtle, adversarial and contrast-pair clauses, and a human-verified probe set of real clauses from public Indian terms and leases — and freezes them before any model is evaluated. Use when the human types /phase-1b-testsets.
---

# Phase 1b — Hard test sets, frozen before modelling

**Why this phase exists.** A random 10% test split of the training distribution only
shows that the model learned that distribution, and obvious traps are easy. UnTrap's
claims need to hold on clauses that are subtle, phrased in ways never seen in training,
and taken from real documents. Method: behavioural testing in the style of CheckList
(Ribeiro et al., ACL 2020) — minimum-functionality items, invariance groups and
directional contrast pairs — plus a real-world probe set.

## Preconditions
`python gates/gate.py --phase 1` must be PASS / PASS_WITH_WARNINGS. Otherwise stop.

## Hard rules
- **Never used for training, threshold tuning, model selection or feature design.** Only
  `scripts/eval/eval_challenge.py` reads these files. If a result disappoints, the fix is
  improving training data or features, never editing a test item.
- **Write this phase in a fresh conversation**, without reading `data/custom/` templates.
  Do not reuse any Phase 1 `template_family`, vendor name list or sentence frame.
- After the human tags `testsets-frozen`, these files are read-only. Any later change
  becomes `challenge_v2.jsonl` with a changelog entry, and the gate reports both versions.

## Tasks

### 1. `docs/ANNOTATION_GUIDE.md` (write first; everything is labelled against it)
For each label: a precise definition, what makes a clause positive, what does NOT
(fair-practice boundaries), 3 positive and 3 negative examples, and edge-case rules.
Anchor the definitions in the statutes, without legal conclusions:
- `auto_renewal_trap`: recurring charge without clear advance notice / opt-out, OR
  cancellation materially harder than sign-up, OR silent trial-to-paid or price change.
  Fair: RBI-style pre-debit alert ≥ 24 h with opt-out, and cancellation in the same channel.
- `data_selling`: personal data sold, rented, traded or shared for third-party
  monetisation, or consent bundled with or required for the core service, or
  opt-out-only (pre-ticked) sharing for marketing. Fair: service providers bound by
  contract, legal requirements, explicit opt-in.
- `forced_arbitration`: arbitrator appointed or controlled by one party, or waiver of
  consumer commission / rent authority access. Fair: mutually agreed or institutional
  independent appointment, and consumer forums preserved.
- `hidden_non_refundable_deposit`: forfeiture or fixed deductions regardless of actual,
  documented loss (flat painting fees, whole-deposit forfeiture, "non-refundable"
  deposits). Fair: deductions only for documented damage or dues, with a refund timeline.

### 2. Challenge suite `data/challenge/challenge_v1.jsonl` (≥ 600 items)
Row fields: `id, text, labels (4 keys), category, test_type (MFT|INV|DIR),
pair_id, group_id, difficulty (1-3), rationale, author ("ai-drafted"), reviewed_by`.

At least 12 categories, ≥ 40 items each, mixing positives and fair items:

| Category | What makes it hard |
|---|---|
| `euphemism_data_selling` | "ecosystem partners", "value-exchange programmes", "commercial affiliates who may compensate us" |
| `negation_long_scope` | negation 15–40 tokens before the trigger; stacked verb lists |
| `exception_flip` | "we do not sell your data, except to partners who …" (positive) |
| `consent_mechanics` | opt-in (fair) vs opt-out or pre-ticked (positive) vs bundled-with-service (positive) |
| `definition_indirection` | the trap only appears through a defined term ("'Partners' includes data brokers" … "we share with Partners") |
| `numeric_thresholds` | 1-hour vs 24-hour pre-debit notice; 45-day vs anytime cancellation; refund in 7 vs 90 days |
| `disguised_unilateral_arbitration` | arbitrator "nominated by the Lender's legal department", "from a panel maintained by the Company"; fair: independent institutional appointment |
| `deposit_forfeiture_subtle` | lock-in forfeiture, one month's rent as fixed painting charge, "maintenance deposit (non-refundable)"; fair: receipts-based deduction |
| `auto_renewal_subtle` | renewal "at then-current rates", silent price escalation, email-only cancellation to a named address 30 days before |
| `indian_register` | Indian English and Hinglish, lakh/crore, Rs./INR/₹ formats, lease idioms (lock-in, society maintenance, token advance) |
| `buried_long_context` | one trap sentence inside a 150–400-word passage of ordinary terms |
| `scary_but_fair` | dense trigger words (AutoPay, arbitration, deposit, third party), fully fair |
| `noise_ocr` | typos, ALL CAPS, broken lines, bullet fragments, as INV variants of other items |
| `multi_label` | two or three traps in one clause or passage |

- **Contrast pairs (DIR):** ≥ 150 pairs that share a `pair_id` and differ by a minimal
  edit ("may" → "will not", "24 hours" → "1 hour", "mutually appointed" → "appointed by
  the Company") that flips at least one label.
- **Invariance groups (INV):** ≥ 60 groups of 3–5 paraphrases or noise variants that
  share a `group_id` and must get the same labels.
- ≥ 60 positives per label; ≥ 250 fair items that still contain trap vocabulary.
- Write `data/challenge/README.md`: the taxonomy, counts per category, construction
  method and the CheckList citation, and that the items are AI-drafted and human-reviewed.

### 3. Real-world probe `data/probe/real_world_in.jsonl` (≥ 80 clauses; aim for 150)
Collect real clauses from **public** pages with the browser: terms of use, subscription
and auto-debit terms, privacy notices, refund policies and rent agreement formats of
Indian services. Cover OTT and music, telecom, edtech and coaching, gyms, BNPL and
fintech, e-commerce, food and ride apps, co-living and rental platforms, and bank
e-mandate terms. At least 20 distinct sources.
- No logins, paywalls or scraping tools. Open each page normally, copy only the relevant
  clause (at most 3 sentences), and record `source_url, site_category, section_heading,
  accessed_on` in `data/probe/SOURCES.csv`.
- Collect what is really there. Most real clauses are fair: that's fine and important,
  because it measures false alarms. Do not edit text except whitespace.
- Fields as in the challenge suite, plus `proposed_labels, proposal_rationale,
  final_labels, verified_by: "PENDING"`. You propose; the human decides.
- Write `data/audit/probe_audit.csv` (`id, text, source_url, proposed_labels, rationale,
  my_labels, note`) for the human to fill in, and `scripts/apply_probe_audit.py`, which
  copies the human's labels into `final_labels` and sets `verified_by`.
- Optional second annotator: `data/audit/probe_audit_annotator2.csv` without the
  proposals; the report computes Cohen's kappa when it is filled in.
- The repository must stay **private**: the probe stores short excerpts of third-party
  text for research evaluation only. Note this in `data/probe/README.md`.

### 4. `scripts/eval/testset_report.py` → `reports/testset_report.json`
Schema in `gates/REPORT_SCHEMAS.md`. Includes leakage checks against train and val:
exact or near duplicates, TF-IDF cosine ≥ 0.90 (vectorizer fit on train only), and shared
`template_family`.

### 5. `tests/test_testsets.py` (≥ 5 tests)
Schema valid; every `pair_id` has exactly 2 items whose labels differ; every `group_id`
has ≥ 3 items with identical labels; no leakage; probe rows all have a `source_url`.

## Gate
1. Run `python gates/gate.py --phase 1b`. The manual checks will fail until the human
   finishes the audit. That's expected.
2. Tell the human to fill `data/audit/probe_audit.csv`, run
   `python scripts/apply_probe_audit.py`, read ≥ 5 items per challenge category, sign
   `gates/signoffs/phase-1b.yaml`, re-run the gate, and when it passes, run:
   `git add -A`, `git commit -m "phase-1b: test sets"`, `git tag testsets-frozen`.
3. Walkthrough: counts per category, label balance, leakage numbers, the list of probe
   sources, and 2 example items from every category. Stop. Do not start Phase 2.
