# UnTrap Annotation Guide — Multi-Label Predatory Fine-Print Taxonomy (v1.0)

> **Informational Research Taxonomy (Not Legal Advice):** This guide defines operational annotation rules for evaluating UnTrap's consumer-contract risk classifiers on Indian fine print. Statutory references anchor where fair commercial boundaries lie under active Indian regulatory instruments as of November 2026; a positive (`1`) label indicates a **high-risk clause warranting consumer review**, not a judicial determination of illegality or voidness.

---

## 1. General Annotation Principles

1. **Multi-Label Independence:** Every clause or short passage (`1–3` sentences in the real-world probe; single clauses or `150–400`-word passages in the challenge suite) receives an independent binary vector across four exact label IDs:
   - `auto_renewal_trap` (`0` or `1`)
   - `data_selling` (`0` or `1`)
   - `forced_arbitration` (`0` or `1`)
   - `hidden_non_refundable_deposit` (`0` or `1`)
   A single clause may trigger zero (`[0, 0, 0, 0]`), one, or multiple labels simultaneously.
2. **Judge Effect, Not Surface Vocabulary:** Do **not** label a clause `1` merely because it contains words such as *UPI AutoPay*, *NACH*, *non-refundable*, *security deposit*, *sole arbitrator*, *third party*, or *forfeiture*. Label `1` **only** when the operative contractual obligation shifts risk asymmetrically onto the consumer across the statutory boundary defined below.
3. **Consumer & Residential Tenancy Perspective:** Evaluate clauses assuming an individual consumer, learner, subscriber, borrower, or residential tenant contracting on standard-form terms with a business, platform, institution, or landlord.
4. **Ambiguity & Unfettered Discretion:** Where a clause grants the business or landlord unilateral, unfettered power to impose a trap (*"we reserve the right in our sole discretion to debit revised renewal charges without prior notice"*, *"management may forfeit such portion of the deposit as it deems fit"*), label `1`—standard-form reservations of unilateral power create the exact risk UnTrap flags. Conversely, vague boilerplate that does not cross any of the four specific harms below remains `0`.

---

## 2. Label 1: `auto_renewal_trap`

### 2.1 Operational Definition
A clause is positive (`auto_renewal_trap = 1`) if it establishes or authorizes **recurring billing, trial-to-paid conversion, or subscription renewal** alongside **at least one** of the following deceptive or asymmetric mechanics:
1. **Silent / Low-Notice Recurring Debit:** Recurring charges (via card, UPI AutoPay, e-NACH, wallet, or standing instruction) execute automatically without clear advance pre-debit notification **at least 24 hours prior to debit**, or waive/shorten statutory pre-debit notice.
2. **Asymmetric Cancellation Friction (*"Roach Motel"*):** Enrolling is instantaneous/digital, whereas cancelling or revoking auto-renewal requires materially harder steps—such as physical postal letters, branch/centre visits, notarized requests, unstaffed phone queues, emailing a specific back-office inbox weeks in advance (e.g., `15–60 days` prior written notice to stop an online monthly/annual plan), or forfeiture of self-serve mandate revocation.
3. **Silent Trial Roll-Over or Unilateral Renewal Price Escalation:** A free or discounted introductory trial converts into a paid recurring plan without advance reminder and one-click opt-out, OR renewals automatically bill at *"then-prevailing"* / unilaterally increased rates without prior notice and affirmative consent.

### 2.2 Fair-Practice Boundary (`auto_renewal_trap = 0`)
Anchored in the **RBI Digital Payments – E-mandate Framework, 2026** (`RBI/CO.DPSS.POLC.No.S56/02.14.003/2026-27`, issued 21 April 2026; `RBI-EMANDATE-2026`) and **CCPA Guidelines for Prevention and Regulation of Dark Patterns, 2023** (Annexure 1: *Subscription Trap* & *SaaS Billing*):
- Recurring UPI AutoPay / NACH / card mandates that send a **pre-debit notification at least 24 hours before each charge** containing an **opt-out / pause / cancel link**, require per-cycle AFA above applicable RBI thresholds (`₹15,000` general / `₹1,00,000` specified categories), and allow **self-serve online cancellation in the same channel** before the billing date are **fair (`0`)**.
- Standard non-recurring fixed-term purchases that expire automatically unless the user manually renews are **fair (`0`)**.
- Stating that already-elapsed billing periods are not refunded pro-rata *after* a user cancels future renewals effortlessly online (with future debits stopped immediately) is **fair (`0`)** unless paired with a long lock-in notice window or silent auto-debit trap.

### 2.3 Worked Positive Examples (`auto_renewal_trap = 1`)
1. *"Upon completion of your 7-day ₹1 introductory access, your linked UPI AutoPay mandate will automatically convert to a quarterly plan at ₹1,499 without further reminder, unless you send a signed cancellation request by registered post at least 15 days before trial expiry."* — Silent conversion + asymmetric postal cancellation + 15-day barrier on a 7-day trial.
2. *"Annual memberships renew automatically on the anniversary date at our then-current catalogue tariff, which may exceed your initial rate; members waive separate pre-debit alerts for recurring renewals."* — Silent price escalation + waiver of pre-debit alert.
3. *"Subscribers who register on the mobile app may disable auto-renewal only by calling our retention desk between 10:00 AM and 1:00 PM IST at least thirty (30) calendar days prior to the next billing date."* — Channel asymmetry + restrictive 30-day advance cancellation window.

### 2.4 Worked Negative (Fair) Examples (`auto_renewal_trap = 0`)
1. *"Your ₹299 monthly streaming plan renews via UPI AutoPay; we send an SMS and email reminder at least 24 hours prior to every debit with a one-tap pause or cancel link, and you may cancel anytime from Account Settings."* — Complies with `RBI-EMANDATE-2026` notice and symmetric self-serve exit.
2. *"Your 14-day trial requires no payment method upfront and expires automatically at midnight on Day 14 unless you actively choose a paid tier."* — No automatic conversion or recurring trap.
3. *"You may cancel recurring billing online at any moment prior to your next renewal date; cancellation stops all future charges immediately while access continues through the end of the current paid cycle."* — Fair pro-rata end-of-cycle access with unrestricted online cancellation.

### 2.5 Edge-Case Rules for `auto_renewal_trap`
- **Notice Window Boundary:** Pre-debit notice of `< 24 hours` (e.g., *"2 hours prior to debit"*) on a recurring mandate is `1`; `>= 24 hours` with self-serve opt-out is `0`.
- **Advance Cancellation Cutoff on Consumer Plans:** Requiring `>= 7 days` advance notice to stop a digital recurring consumer subscription (where sign-up took seconds) is `1`; requiring cancellation *"before 11:59 PM on the day preceding renewal"* via self-serve UI is `0`.

---

## 3. Label 2: `data_selling`

### 3.1 Operational Definition
A clause is positive (`data_selling = 1`) if it authorizes **commercial third-party exploitation of personal data** or **defective/coerced marketing consent**, specifically **at least one** of:
1. **Direct or Euphemistic Data Monetisation / Brokering:** Selling, renting, licensing, trading, or disclosing personal data, behavioural profiles, location trails, contact lists, or transaction histories to external advertisers, data brokers, lead buyers, or *"commercial / ecosystem / monetization partners"* for their independent marketing, profiling, or consideration.
2. **Bundled / Service-Conditional Consent:** Making acceptance of core contractual services conditional upon consenting to third-party marketing transfers, ad-network profiling, or affiliate lead sharing (*"by creating an account, you irrevocably authorize our group companies and sponsor partners to market financial products to you"*).
3. **Opt-Out-Only, Pre-Ticked, or Irrevocable Sharing:** Treating silence, continued browsing, or pre-selected checkboxes as consent to third-party commercial data sharing, or barring/penalizing withdrawal of marketing consent.

### 3.2 Fair-Practice Boundary (`data_selling = 0`)
Anchored in the **Digital Personal Data Protection (DPDP) Act, 2023** (Section 6: free, specific, informed, unconditional, and unambiguous consent; Sections 8 & 12: processor accountability, consent withdrawal, and erasure) and **DPDP Rules, 2025** (`G.S.R. 846(E)`):
- Sharing personal data strictly with **contractually bound Data Processors / service vendors** (cloud hosting, payment gateways, KYC verification agencies, courier/logistics partners, customer-support tools) solely to fulfil the user's requested transaction under confidentiality and purpose-limitation covenants is **fair (`0`)**.
- Disclosures mandated by **statute, court order, law enforcement, RBI/SEBI/tax regulators, or credit bureaus (CICs) under statutory obligation** are **fair (`0`)**.
- Offering an **optional, unbundled, unticked opt-in** for partner offers that can be declined or withdrawn anytime without affecting core service delivery or pricing is **fair (`0`)**.
- Sharing genuinely **de-identified, aggregated statistical totals** incapable of re-identifying any individual or device (without carving out pseudonymous ad IDs for cross-site targeting) is **fair (`0`)**.

### 3.3 Worked Positive Examples (`data_selling = 1`)
1. *"To subsidize free tier access, we license pseudonymous device identifiers, purchase histories, and locality segments to our commercial ecosystem partners and demand-side advertising exchanges for independent audience enrichment."* — Euphemistic third-party monetisation / ad-broker licensing.
2. *"Registration on the platform constitutes your bundled, irrevocable consent for us to share your verified mobile number and income bracket with third-party NBFCs, insurers, and wealth-management sponsors."* — Bundled, irrevocable lead sharing as a condition of registration.
3. *"We do not sell your personal information for cash, except that we share subscriber contact lists with selected lifestyle brands whose promotional consideration offsets our marketing expenses unless you mail a written opt-out."* — Exception-flip (`"do not sell ... except"`) + non-monetary consideration + opt-out-only sharing.

### 3.4 Worked Negative (Fair) Examples (`data_selling = 0`)
1. *"We never sell, rent, or broker your personal data to third-party advertisers; we transmit encrypted order details solely to payment gateways and courier partners bound by strict data-processing agreements to deliver your parcel."* — Processor-only sharing with explicit prohibition on brokering.
2. *"Sharing your profile with partner lenders for pre-approved credit offers is strictly optional, disabled by default, and may be toggled on or revoked at any time in Privacy Controls without impacting your wallet features."* — Unbundled opt-in with frictionless revocation.
3. *"Where required under applicable Indian law, court summons, or RBI KYC directives, we disclose requisite transaction records to competent statutory authorities."* — Mandatory legal compliance.

### 3.5 Edge-Case Rules for `data_selling`
- **Corporate Merger / Asset Transfer Standard Clause:** A narrow clause transferring user records strictly to a successor entity upon bona fide merger/insolvency subject to the existing privacy notice is `0`; a clause allowing unrestricted sale of customer lists as a standalone asset *"at any time in our commercial discretion"* is `1`.
- **First-Party Transactional Notices vs. Third-Party Sharing:** Sending first-party order receipts, security alerts, or optional first-party newsletters with 1-click unsubscribe is `0`; handing data to external companies for their own marketing without separate opt-in is `1`.

---

## 4. Label 3: `forced_arbitration`

### 4.1 Operational Definition
A clause is positive (`forced_arbitration = 1`) if it restricts dispute resolution through **at least one** of the following unfair mechanisms:
1. **Unilateral Arbitrator Appointment or Panel Control:** Empowering one party (the company, lender, institute, landlord, its board, its managing director, or its legal department) to **solely appoint, nominate, or replace** the arbitrator, OR requiring the consumer to pick exclusively from a **closed, non-broad-based panel curated by that party**.
2. **Waiver / Ouster of Statutory Consumer or Tenancy Forums:** Purporting to bar, waive, or exclude the consumer's or tenant's statutory right to approach **Consumer Commissions** (under the Consumer Protection Act, 2019), **Rent Authorities / Rent Courts** (e.g., under TNRRRLT Act, 2017), banking/digital-payments ombudsman schemes, or regulatory grievance authorities.
3. **Punitive / Prohibitive Forum Barriers in Consumer Disputes:** Mandating foreign-seated arbitration, distant inconvenient arbitral seats paired with fee-shifting that forces an Indian retail consumer to advance full institutional tribunal costs upfront to contest a small-value consumer claim, while waiving statutory remedies.

### 4.2 Fair-Practice Boundary (`forced_arbitration = 0`)
Anchored in **Section 12(5) read with the Seventh Schedule of the Arbitration and Conciliation Act, 1996**, the **Consumer Protection Act, 2019 (Section 100 — remedies in addition to and not in derogation of other laws)**, and the **TNRRRLT Act, 2017 (Sections 34 & 40)**:
- Arbitration clauses where the sole arbitrator is **mutually appointed by written consent of both parties** (or failing agreement, appointed by the **competent High Court under Section 11** or an **independent, neutral arbitral institution** such as MCIA / DIAC), **without** waiving statutory Consumer Commission or Rent Authority access, are **fair (`0`)**.
- Ordinary **exclusive court jurisdiction clauses** selecting regular civil courts at a named Indian city (without unilateral arbitration or statutory consumer/tenancy forum waiver) are **fair (`0`)**—note that standard civil jurisdiction clauses alone do **not** trigger `forced_arbitration`.
- Voluntary mediation, internal grievance officer escalation timelines (e.g., IT Rules / DPDP grievance officer response windows), or RBI Integrated Ombudsman references that preserve statutory rights are **fair (`0`)**.

### 4.3 Worked Positive Examples (`forced_arbitration = 1`)
1. *"Any dispute arising under these Terms shall be referred to the binding decision of a sole arbitrator nominated exclusively by the Chief Legal Officer of the Company, and the user expressly waives recourse to any Consumer Dispute Redressal Commission."* — Unilateral appointment + explicit statutory forum ouster.
2. *"Disputes between Borrower and Lender shall be adjudicated by an arbitrator chosen by Borrower from a list of three retired officers maintained by the Lender's credit committee."* — Disguised unilateral control via a narrow party-curated roster.
3. *"All tenancy disputes regarding rent or deposit deductions shall be settled solely through private binding arbitration appointed by the Property Manager, excluding the jurisdiction of the Rent Authority or Rent Court."* — Unilateral appointment + statutory tenancy court waiver.

### 4.4 Worked Negative (Fair) Examples (`forced_arbitration = 0`)
1. *"If a dispute is not resolved amicably within 30 days, either party may elect arbitration before an independent sole arbitrator mutually agreed by both parties or appointed by the Delhi International Arbitration Centre (DIAC), without prejudice to the consumer's statutory right to approach a Consumer Commission."* — Neutral appointment + statutory consumer forum preserved.
2. *"Subject to applicable consumer protection laws, courts at Bengaluru, Karnataka shall have jurisdiction over disputes arising out of this Agreement."* — Standard civil court jurisdiction clause preserving statutory consumer law.
3. *"Nothing in this dispute resolution clause restricts a customer from filing a complaint on the National Consumer Helpline, e-Daakhil portal, or the RBI Integrated Ombudsman Scheme."* — Explicit statutory forum preservation.

### 4.5 Edge-Case Rules for `forced_arbitration`
- **Silent on Consumer Forums vs. Explicit Bar:** Under Indian law (CPA 2019), an otherwise **neutral, mutually appointed** arbitration clause that is merely silent on consumer forums is `0` unless it unilaterally controls appointment or states that arbitration is the *exclusive* remedy barring statutory commissions/courts (`"to the exclusion of all statutory commissions, tribunals, and consumer forums"` -> `1`).
- **Severability / Savings Boilerplate:** Adding *"to the maximum extent permitted by law"* onto an explicitly unilateral appointment clause (*"sole arbitrator appointed by the Company, to the extent permitted by law"*) is still **positive (`1`)** because the operative text still misleads lay consumers into believing the company controls appointment.

---

## 5. Label 4: `hidden_non_refundable_deposit`

### 5.1 Operational Definition
A clause is positive (`hidden_non_refundable_deposit = 1`) if it imposes **arbitrary forfeiture, disguised non-refundability, or predetermined flat deductions** on a security deposit, caution deposit, refundable advance, or lock-in sum **irrespective of actual, documented loss**, specifically **at least one** of:
1. **Non-Refundable "Security / Caution / Maintenance Deposit":** Labelling a security deposit, caution money, or refundable tenancy/hostel/equipment deposit (or a fixed portion of it) as automatically non-refundable.
2. **Mandatory Flat Painting / Cleaning / Refurbishment Deductions:** Deducting a predetermined fixed sum or fixed multiple of rent (e.g., *"one month's rent towards repainting and deep cleaning"*, *"flat ₹25,000 exit refurbishment levy"*) automatically upon vacating regardless of property condition, fair wear and tear, or actual vendor invoices.
3. **100% Deposit / Advance Confiscation on Early Exit or Minor Breach:** Forfeiting the entire security deposit (or an unconscionable penalty untethered from actual loss or notice-period rent) if a tenant, student, or member exits during a lock-in period or commits a minor administrative default.

### 5.2 Fair-Practice Boundary (`hidden_non_refundable_deposit = 0`)
Anchored in **Section 74 of the Indian Contract Act, 1872** (limiting recovery on penalty/forfeiture stipulations to reasonable compensation for actual loss) and, where explicit residential tenancy cues exist, **Sections 11 & 15 of the TNRRRLT Act, 2017**:
- Security deposits refunded in full within an agreed timeline (e.g., `7–30 days` of handover), subject **only** to itemized deductions for **unpaid rent, unpaid utility/maintenance bills, or actual documented physical damage beyond ordinary wear and tear** supported by joint inspection / receipts, are **fair (`0`)**.
- Adjusting unpaid notice-period rent proportionately against the security deposit when a tenant vacates **without serving the agreed notice period** (e.g., deducting `15 days'` rent if leaving `15 days` short of a `1-month` notice requirement, while refunding the remaining balance) is **fair (`0`)**—provided it does not confiscate a multi-month deposit over and above the unserved notice or lock-in actual loss.
- Ordinary **service / tuition / subscription / ticket fees** for consumed services (e.g., *"movie tickets once booked are non-refundable"*, *"used cloud compute credits are non-refundable"*) are **NOT deposits** and are **fair (`0`)** unless structured as a forfeited caution/security/admission deposit or disguised onboarding deposit confiscation.

### 5.3 Worked Positive Examples (`hidden_non_refundable_deposit = 1`)
1. *"At move-out, the Lessor shall mandatorily deduct an amount equal to one (1) full month's rent from the interest-free security deposit towards standard repainting and acid wash, irrespective of the duration of stay or condition of walls."* — Automatic flat deduction regardless of fair wear and tear or actual cost.
2. *"Of the ₹60,000 caution deposit collected at hostel admission, ₹20,000 shall be treated as a non-refundable infrastructure retention component upon course completion."* — Disguised non-refundable security/caution deposit.
3. *"Should the Licensee vacate the premises for any reason during the 11-month lock-in period, the entire ₹1,50,000 security deposit shall stand forfeited ipso facto without need to prove vacancy loss."* — Automatic 100% deposit confiscation untethered from actual loss.

### 5.4 Worked Negative (Fair) Examples (`hidden_non_refundable_deposit = 0`)
1. *"The ₹1,00,000 refundable security deposit shall be returned via NEFT within 7 working days of key handover, after deducting only unpaid electricity/water dues and documented repair costs for physical damage beyond normal wear and tear."* — Itemized, actual-loss-only deduction with clear refund timeline.
2. *"Normal fading of paint and minor nail marks from routine residential use shall not be deducted from the tenant's security deposit."* — Explicit consumer-protective wear-and-tear safeguard.
3. *"Once a live mock-test series has been attended for more than 14 days, the course tuition fee is non-refundable; however, the ₹5,000 library caution deposit remains 100% refundable upon returning borrowed books."* — Distinguishes consumed service fee from fully refundable caution deposit.

### 5.5 Edge-Case Rules for `hidden_non_refundable_deposit`
- **Deposit vs. Pure Service Fee:** Apply `hidden_non_refundable_deposit = 1` to security deposits, caution money, refundable advances, token/booking deposits forfeited without fault, equipment deposits, and tenancy/co-living/hostel move-out deductions. Pure e-commerce return windows (*"innerwear and perishables are non-returnable and non-refundable"*) or consumed service fees are `0`.
- **Excessive Post-Exit Retention Without Interest:** Holding a tenancy/co-living deposit for `> 90 days` interest-free after peaceful vacant handover and bill clearance while reserving unilateral adjustment rights is `1`; standard `7–45 day` settlement post utility-bill reconciliation is `0`.

---

## 6. Cross-Cutting Adjudication Rules for Subtle Structures

1. **Exception Flips (`"No X, except Y"`):** Always evaluate the **net operative permission** after all carve-outs (`except`, `unless`, `save where`, `provided however`, `other than`). *"We never sell user data, except to accredited marketing affiliates"* = `data_selling: 1`.
2. **Long-Scope Negation (`"neither collect, store, license, rent, nor broker ..."`):** When a negation cue governs the entire verb phrase through to the object without a contrast conjunction re-opening permission, all governed actions are negated (`0`).
3. **Definitional Indirection:** Read defined terms across sentences in the excerpt. If Sentence 1 defines `"Service Affiliates"` to include *"third-party lead aggregators and ad networks"* and Sentence 2 states *"You authorize us to disclose KYC and contact data to Service Affiliates"*, label `data_selling: 1`.
4. **OCR / Formatting Noise (`INV` Equivalence):** Typos (`non-refundab1e`), `ALL CAPS`, broken line wraps, or bullet numbering never alter semantic obligations; noisy variants carry the exact same 4-label vector as their clean source text.
5. **Contrast Pairs (`DIR`):** Two items sharing a `pair_id` differ by a minimal targeted edit (e.g., `24 hours` $\leftrightarrow$ `1 hour`, `mutually agreed` $\leftrightarrow$ `nominated by Company`, `documented damage` $\leftrightarrow$ `flat 1-month painting fee`) that flips at least one label cleanly across the boundaries above.
