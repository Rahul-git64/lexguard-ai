# Demo spectrum: five contracts, fair to predatory

Each PDF was sent to the local server (`POST /api/v1/analyze`, `use_llm=false`, sending
`filename` and base64 `file_b64`) on 2026-12-01, after the server was restarted with the
safeguard check. All five were digital PDFs, so no OCR was needed. Model: Track A
(LightGBM + exact TreeSHAP, CPU). Nothing was changed to alter these scores.

The score is 100 × (1 − ∏(1 − weight/100)) over all findings. Model findings carry more
weight the more confident the model is. Rule findings have fixed weights.

## Current results (heading split + backup rules)

Run on 2026-12-01 against the `lexguard.py` dated 02:01:43, which splits headings from
clauses and adds backup rules for deposit forfeiture and one-sided arbitrators. The
server on port 8000 was still the process started at 01:57:51, running the older code.
So this run used an identical copy of the current code served from `C:\LexGuard-Demo`
on port 8010.

| File | Pages | Score | Verdict | Findings | Finding titles | total_ms |
|---|---|---|---|---|---|---|
| 1_fair_streaming_terms.pdf | 1 | 4 | Looks okay | 1 | Auto-renewal trap (safeguards found) | 96.6 |
| 2_moderate_gym_membership.pdf | 1 | 43 | Read carefully before you agree | 3 | Auto-renewal trap; Price can go up on renewal; Payments are final | 29.1 |
| sample_chennai_lease.pdf | 2 | 64 | Think twice before signing | 5 | Deposit forfeiture; Forced arbitration; You could lose your deposit; The other side picks the judge; Payments are final | 35.3 |
| roblox t&c.pdf | 57 | 78 | Think twice before signing | 9 | Auto-renewal trap; Data selling; Forced arbitration; You can't join group complaints; They can close your account; Payments are final; They get rights over your content; Their responsibility is limited; Using it means you agreed | 749.2 |
| 3_predatory_bnpl_loan.pdf | 1 | 80 | Think twice before signing | 9 | Data selling; Auto-renewal trap; Forced arbitration; They can change the rules; They can close your account; You can't join group complaints; Payments are final; Penalties or extra charges; Using it means you agreed | 29.6 |

**What changed:** only the Chennai lease, which went from 48 to 64.
- The new "The other side picks the judge" rule now quotes clause 5, the sole arbitrator
  unilaterally appointed by the landlord. No finding quoted that clause before.
- Headings now stand alone (9 clauses instead of 7), but the model's two findings and
  the new "You could lose your deposit" rule still quote heading text ("SPECIAL DEPOSIT
  FORFEITURE & DISPUTE CLAUSES." and "Page 2 of 2 … Compulsory Arbitration 4"), not
  clause 4 itself. The painting deduction and 100% forfeiture in clause 4 are still
  quoted only by "Payments are final".
- Model "Forced arbitration" probability fell from 0.60 to 0.49.

The other four documents scored exactly as in the previous run. Roblox now splits into
739 clauses instead of 692.

## Previous results (with safeguard check)

| File | Pages | Score | Verdict | Findings | Finding titles | total_ms |
|---|---|---|---|---|---|---|
| 1_fair_streaming_terms.pdf | 1 | 4 | Looks okay | 1 | Auto-renewal trap (safeguards found) | 167.5 |
| 2_moderate_gym_membership.pdf | 1 | 43 | Read carefully before you agree | 3 | Auto-renewal trap; Price can go up on renewal; Payments are final | 44.2 |
| sample_chennai_lease.pdf | 2 | 48 | Read carefully before you agree | 3 | Deposit forfeiture; Forced arbitration; Payments are final | 48.1 |
| roblox t&c.pdf | 57 | 78 | Think twice before signing | 9 | Auto-renewal trap; Data selling; Forced arbitration; You can't join group complaints; They can close your account; Payments are final; They get rights over your content; Their responsibility is limited; Using it means you agreed | 918.9 |
| 3_predatory_bnpl_loan.pdf | 1 | 80 | Think twice before signing | 9 | Data selling; Auto-renewal trap; Forced arbitration; They can change the rules; They can close your account; You can't join group complaints; Payments are final; Penalties or extra charges; Using it means you agreed | 42.6 |

The fair document's 167.5 ms was the first request after the restart. The other demo
documents took 43–48 ms each.

## Why each document scored that way

- **Fair streaming terms (4).** The model still flags "You may pay through UPI AutoPay"
  (probability 0.94). This time the safeguard check finds a 24-hour alert before
  each debit and online cancellation elsewhere in the same document, and no
  "no reminder / branch only" wording. So the finding drops to weight 4 and is labelled
  "(safeguards found)".
- **Moderate gym membership (43).** The model flags the e-NACH instalment sentence (weight
  30). Two rules now also fire: "renew … at the then-current price" (Price can go up on
  renewal) and "fees already paid … are not refundable" (Payments are final). This
  matches what the contract actually contains.
- **Chennai lease (48).** Both model findings fire on a page-heading line, "SPECIAL DEPOSIT
  FORFEITURE & DISPUTE CLAUSES … Compulsory Arbitration 4". The text extractor merged it
  with the start of clause 4. The real clause 4 (a compulsory one-month painting
  deduction and 100% forfeiture) is quoted only by the "Payments are final" rule. Clause 5
  (a sole arbitrator appointed by the landlord, with Rent Court and Consumer Commission
  waived) is not quoted by any finding. The score band is reasonable, but the evidence
  shown to the user is weak, and the arbitration clause deserves a stronger finding than
  it gets.
- **Roblox terms (78).** 57 pages, 692 clauses, scored in under a second.
  - Correct findings: auto-renewing Developer Subscriptions, binding individual
    arbitration with a class-action waiver, revoking Robux without refund, a perpetual
    licence over uploaded content, and agreement by use.
  - False positive: the model's "Data selling" (0.76) quotes a clause about selling a
    creator asset on the Creator Store, not personal data.
  - Weak quote: the "Their responsibility is limited" quote comes from the
    table-of-contents text.
  - PDF text extraction drops some words, such as the company name, so a few quotes read
    with gaps.
- **Predatory BNPL loan (80).** Unchanged from before. Three confident model findings
  (data sale to lead buyers, silent e-NACH with branch-only cancellation, a
  company-appointed arbitrator with no consumer-forum access) plus six rule findings.

## Before safeguard check (first run, same day)

| File | Score | Verdict | Findings | Finding titles | total_ms |
|---|---|---|---|---|---|
| 1_fair_streaming_terms.pdf | 29 | Read carefully before you agree | 1 | Auto-renewal trap | 18.8 |
| 2_moderate_gym_membership.pdf | 30 | Read carefully before you agree | 1 | Auto-renewal trap | 28.9 |
| 3_predatory_bnpl_loan.pdf | 80 | Think twice before signing | 9 | Data selling; Auto-renewal trap; Forced arbitration; They can change the rules; They can close your account; You can't join group complaints; Payments are final; Penalties or extra charges; Using it means you agreed | 26.3 |

**What changed and why:** the new safeguard check down-weights a model finding to 4 when
the same document also contains the matching consumer protections and none of the
damning wording. That fixed the fair document's false positive (29 → 4). The same
restart also added rule coverage in `backend/app/lexguard.py`: a "Price can go up on
renewal" rule, and "not refundable" now triggers "Payments are final". That rule change,
not the safeguard check, is why the gym rose from 30 to 43. The BNPL loan was unaffected.
The fair and moderate documents now separate clearly (4 vs 43), where before they did not
(29 vs 30).

*Informational only, not legal advice.*
