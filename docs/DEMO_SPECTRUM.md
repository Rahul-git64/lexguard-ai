# Demo spectrum: three contracts, fair to predatory

Each PDF in `demo_docs/` was sent to the local server (`POST /api/v1/analyze`,
`use_llm=false`, sending `filename` and base64 `file_b64`) on 2026-12-01. All three were
digital PDFs with one page each, so no OCR was needed. Model: Track A (LightGBM + exact
TreeSHAP, CPU). Nothing was changed to alter these scores.

The score is 100 × (1 − ∏(1 − weight/100)) over all findings. Model findings carry more
weight the more confident the model is. Rule findings have fixed weights.

| File | Score | Verdict | Findings | Finding titles | total_ms |
|---|---|---|---|---|---|
| 1_fair_streaming_terms.pdf | 29 | Read carefully before you agree | 1 | Auto-renewal trap | 18.8 |
| 2_moderate_gym_membership.pdf | 30 | Read carefully before you agree | 1 | Auto-renewal trap | 28.9 |
| 3_predatory_bnpl_loan.pdf | 80 | Think twice before signing | 9 | Data selling; Auto-renewal trap; Forced arbitration; They can change the rules; They can close your account; You can't join group complaints; Payments are final; Penalties or extra charges; Using it means you agreed | 26.3 |

Chennai lease and Roblox terms: not run, because no PDFs for them were found on this
computer.

## Why each document scored that way

- **Fair streaming terms, score 29 (a false positive).** The only finding is the sentence
  "You may pay through UPI AutoPay", flagged as an auto-renewal trap with probability 0.94.
  The document splits into clauses before scoring, so this sentence is judged on its own.
  The protections that make it fair are in the next sentences: a 24-hour SMS and email
  before each debit, and two-tap cancellation. So a fair contract lands in the same band
  as the gym contract.
- **Moderate gym membership, score 30.** One finding: the e-NACH instalment sentence,
  flagged as an auto-renewal trap with probability 1.0. The clause that actually renews
  ("renew automatically for another year at the then-current price") was not flagged.
  Nor were "fees already paid ... are not refundable" or "non-refundable once booked".
  The score sits in the right band, but for the wrong reason.
- **Predatory BNPL loan, score 80.** Three model findings plus six rule findings:
  - Model, data selling (0.99): sharing contacts, location and purchases with lead buyers.
  - Model, auto-renewal trap (0.89): e-NACH debits with no reminder and branch-only
    cancellation.
  - Model, forced arbitration (0.75): a company-appointed sole arbitrator, plus giving up
    the right to go to a consumer forum or court.
  - Rules: one-sided changes, account closure for any reason, class-action waiver,
    non-refundable fees, a monthly fee even if the limit is unused, and agreement by use.
  - These clearly separate it from the other two documents.

**Takeaway:** the predatory document stands out clearly. The fair and moderate documents
do not separate (29 vs 30), because the model treats any affirmative AutoPay or e-NACH
mention as an auto-renewal trap, whatever protections sit in the neighbouring sentences.
This is the same weakness the challenge suite measured: auto_renewal_trap F1 0.5864 and
contrast-pair accuracy 0.3125 in `reports/eval_challenge.json`.

*Informational only, not legal advice.*
