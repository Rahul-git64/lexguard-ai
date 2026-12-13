# Knowledge-graph gaps (CC-4)

The graph only holds law we have an official text for (`legal/sources/`). Below is everything missing,
what it blocks, and **exactly which item in `docs/v2/HUMAN_DOWNLOADS.md` fills it**. Once the file is in
`data/inbox/` and ingested, the gap can be closed by a small task (CC-4b) using `docs/v2/KG_HOWTO_ADD.md`.

| # | Missing | What it blocks now | Fills it | Status in the graph today |
|---|---|---|---|---|
| G1 | Digital Personal Data Protection Act, 2023 | `data_selling` has **no law edges**; guidance shows `laws: []` and "We haven't collected the law text for this yet" | HUMAN_DOWNLOADS.md §2 item 1 (`dpdp_act_2023.pdf`) | gap |
| G2 | DPDP Rules (latest notified version) | `data_selling` consent / notice / withdrawal details | HUMAN_DOWNLOADS.md §2 item 2 (`dpdp_rules.pdf`) | gap |
| G3 | Arbitration and Conciliation Act, 1996 (with Schedules) | `forced_arbitration` and `one_sided_arbitrator` are linked only to CPA s.100 and s.35(1)(a); the rules on who may be an arbitrator are missing | HUMAN_DOWNLOADS.md §2 item 3 (`arbitration_conciliation_act_1996.pdf`) | partial |
| G4 | Supreme Court / High Court judgments on arbitration clauses in consumer contracts and on unilateral appointment of arbitrators | Same two clause types; also `related_case_ids` for them | HUMAN_DOWNLOADS.md §1 (judgment searches, topics "Forced arbitration" and "Company picks the arbitrator") | gap |
| G5 | Indian Contract Act, 1872 | `unilateral_change`, `penalty_fee` and `hidden_non_refundable_deposit` rely only on CPA s.2(46) items | HUMAN_DOWNLOADS.md §2 item 4 (`indian_contract_act_1872.pdf`) | partial |
| G6 | RBI framework on e-mandates / recurring payments, 2026 (`RBI-EMANDATE-2026`) | Added in CC-13: paragraphs 4(b), 6(a), 6(c), linked to `auto_renewal_trap`, pending a person's check. It covers cards / PPI / UPI only; nothing collected for bank-account e-NACH mandates | Check the quotes in KG_REVIEW.csv | done (pending check) |
| G7 | RBI Integrated Ombudsman Scheme (current version) | No ombudsman forum for payment / mandate disputes | HUMAN_DOWNLOADS.md §2 item 6 (`rbi_integrated_ombudsman_scheme.pdf`) | gap |
| G8 | Official "how to file" pages (also the e-Daakhil / e-Jagriti complaint form and the verification / affidavit format the drafter needs): e-Jagriti / e-Daakhil user guide and the National Consumer Helpline page | Forums say "electronic filing where the Commission has notified it" but name no portal, link or helpline number | HUMAN_DOWNLOADS.md §2 item 7 (`how_to_file_e_jagriti.pdf`, `national_consumer_helpline.pdf`) | gap |
| G9 | Consumer Protection (Consumer Disputes Redressal Commissions) Amendment Rules, 2022 and 2023 | Filing-fee amounts are not shown: the 2020 fee table we hold predates the 2021 value limits | **Not in HUMAN_DOWNLOADS.md**: listed on consumeraffairs.gov.in "Acts and Rules" (`CP_CDRC_AmendmentRules2022_1732705759.pdf`, `CDRC Amendment Rules 2023-1_1732707073.pdf`), which allows polite automated download: add both to `INSTRUMENTS` in `scripts/v2/collect_official.py` and run `python -m scripts.v2.collect_official instruments` | gap |
| G10 | E-Commerce (Amendment) Rules, 2026: the sub-rule numbers and the commencement date are not legible in our extracted text | `ECOM-2020-R4-DP-2026` (comply with the Dark Patterns Guidelines) is recorded with "number not legible; in force unknown"; not linked to any clause type | **Not a download**: open `legal/sources/ecommerce_amendment_rules_2026.pdf` and read the numbers and date; add them to the node's notes via the KG review | needs a human read |
| G11 | Consolidated / current versions of the CPA 2019 and the E-Commerce Rules | All provisions note "later amendments, if any, were not collected" | Not in HUMAN_DOWNLOADS.md: India Code (indiacode.nic.in) shows consolidated Acts, but it blocks automated access; download by hand like §2 item 3 | open |
| G12 | A provision saying that signing or accepting standard terms does not waive a consumer's statutory rights (for example the Indian Contract Act, 1872 on agreements in restraint of legal proceedings or opposed to public policy, read from the official text) | The drafter (CC-7) leaves out the "signing does not waive your rights" paragraph when `signed=true` and shows a warning; CPA s.100 ("in addition to ... any other law") does not say this | HUMAN_DOWNLOADS.md §2 item 4 (`indian_contract_act_1872.pdf`); then CC-4b reads it for a provision that supports the sentence, or records that none does | gap |
| G13 | Current RBI rules on data collection and sharing by digital lending apps | `data_selling` still has no law. The PDF linked from the Digital Lending Directions, 2025 page (RBI/2025-26/36) is stamped "Withdrawn" on every page (seen 2026-12-13), so it was not used. Possible successor, not checked: the RBI Credit Facilities Directions of 28 November 2025 | A person finds the current RBI text for this kind of lender and downloads it | gap |

Not gaps but deliberate limits:
- Dark-pattern links (`RELATED_TO`) stay proposals until confirmed in `KG_REVIEW.csv`; guidance labels them
  "related guideline — pending check".
- No case is `verified` yet, so `related_case_ids` is empty for every clause type until `CASE_REVIEW.csv` is applied.
- Seven non-priority clause types use the general templates (DECISIONS.md, 2 December).
