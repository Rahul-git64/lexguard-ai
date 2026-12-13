# ruff: noqa: E501
"""Build the legal knowledge graph (legal/kg/v1/*.yaml) from texts we hold in legal/sources/ (CC-4).

Every Statute / Provision / Regulator / Forum / Deadline / Remedy node and every legal edge quotes the
extracted text of an instrument listed in legal/sources/INDEX.csv. A quote is given as (start, end)
phrases; the builder copies the exact raw span from text.txt (line breaks kept) and stops if a phrase is
missing or if the span crosses a Gazette page header. Nothing is written from memory.

`verified` is always "pending" for new items. When the graph is rebuilt, review decisions already made
(verified / verified_by / verified_on / rejected / review_note) are kept for items whose quote is unchanged.

clause_types.yaml (templates) and dark_patterns.yaml are maintained separately and are not written here.
Usage:  python -m scripts.v2.build_kg      (see docs/v2/KG_HOWTO_ADD.md to add a new law)
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
KG = ROOT / "legal" / "kg" / "v1"
INDEX = ROOT / "legal" / "sources" / "INDEX.csv"
KG_VERSION = "1.0.0"

# short key -> file name in legal/sources/INDEX.csv
SRC = {
    "CPA": "consumer_protection_act_2019.pdf",
    "ECOM": "consumer_protection_ecommerce_rules_2020.pdf",
    "ECOM26": "ecommerce_amendment_rules_2026.pdf",
    "DPG": "ccpa_dark_patterns_guidelines_2023.pdf",
    "JR": "jurisdiction_rules_file_1.pdf",
    "CDRC": "consumer_commission_rules_2020.pdf",
    "PROC": "consumer_commission_procedure_regulations_2020.pdf",
    "EMANDATE": "rbi_emandate_framework_2026.pdf",
}
HEADER_NOISE = re.compile(r"THE GAZETTE OF INDIA|भाग II|भारत का|\[PART II|\[PART III")
LAKH, CRORE = 100_000, 10_000_000

NOTE_PRINCIPAL = "Quoted from the principal instrument as published; the amendments we hold do not change this wording (checked: {checked}). Other amendments we have not collected may exist."
NOTE_ECOM = NOTE_PRINCIPAL.format(checked="E-Commerce (Amendment) Rules 2021 substitutes only rule 4(1); the 2026 Amendment Rules substitute rule 4 sub-rules (4)-(7) [first number not legible in our text], add 4(11)(c) and new sub-rules after 4(11), and change rules 3, 5 and 6, but do not touch 4(3), 4(9) or 4(10)")
NOTE_CPA = "Quoted from the Act as published (Gazette, 9 August 2019). The only amending instrument we hold is a 2020 corrigendum about 'sub-sections (2) and (3)' on page 20, which does not touch this text. Later amendments to the Act, if any, were not collected."

# ---------------------------------------------------------------------------------------------- nodes
STATUTES = [
    dict(id="CPA-2019", name="Consumer Protection Act, 2019", short_name="CPA 2019", year=2019, kind="act", status="in_force",
         src="CPA", q=("This Act may be called the Consumer Protection Act, 2019.", None),
         notes="Status recorded as in force: we hold the notification bringing it into force; not checked against a consolidated official version."),
    dict(id="ECOM-RULES-2020", name="Consumer Protection (E-Commerce) Rules, 2020", short_name="E-Commerce Rules 2020", year=2020, kind="rules", status="in_force",
         src="ECOM", q=("These rules may be called the Consumer Protection (E-Commerce) Rules, 2020.", None),
         notes="Amended by the 2021 and 2026 Amendment Rules we hold. The 2026 commencement date is not legible in our extracted text, so whether the 2026 changes are already in force is unknown."),
    dict(id="DP-GUIDELINES-2023", name="Guidelines for Prevention and Regulation of Dark Patterns, 2023", short_name="Dark Patterns Guidelines 2023", year=2023, kind="guidelines", status="in_force",
         src="DPG", q=("These guidelines may be called the Guidelines for Prevention and Regulation of Dark Patterns, 2023", None),
         notes="Issued by the Central Consumer Protection Authority (Gazette, 30 November 2023 per the digital signature)."),
    dict(id="JURIS-RULES-2021", name="Consumer Protection (Jurisdiction of the District Commission, the State Commission and the National Commission) Rules, 2021",
         short_name="Jurisdiction Rules 2021", year=2021, kind="rules", status="in_force", src="JR",
         q=("These rules may be called the Consumer Protection (Jurisdiction of the District Commission", "Rules, 2021."),
         notes="Sets the value limits under the provisos to CPA s.34(1), s.47(1)(a)(i) and s.58(1)(a)(i). Later amendments, if any, were not collected."),
    dict(id="CDRC-RULES-2020", name="Consumer Protection (Consumer Disputes Redressal Commissions) Rules, 2020", short_name="Commission Rules 2020", year=2020, kind="rules", status="in_force",
         src="CDRC", q=("These rules may be called the Consumer Protection (Consumer Disputes Redressal Commissions) Rules, 2020", None),
         notes="The Acts and Rules page also lists Amendment Rules of 2022 and 2023, which we have not collected (see KG_GAPS.md)."),
    dict(id="PROC-REGS-2020", name="Consumer Protection (Consumer Commission Procedure) Regulations, 2020", short_name="Commission Procedure Regulations 2020",
         year=2020, kind="regulation", status="in_force", src="PROC",
         q=("These regulations may be called the Consumer Protection (Consumer Commission Procedure) Regulations, 2020.", None),
         notes="Regulations as published in 2020; later amendments, if any, were not collected."),
    dict(id="RBI-EMANDATE-2026", name="Digital Payments – E-mandate Framework, 2026", short_name="RBI E-mandate Framework 2026", year=2026, kind="framework", status="in_force",
         identifier="RBI/CO.DPSS.POLC.No.S56/02.14.003/2026-27", src="EMANDATE", q=("(a) These Directions shall be called the", "Framework, 2026”."),
         notes="Issued by the Reserve Bank of India on 21 April 2026; effective immediately (paragraph 1(b)). No withdrawal or amendment notice was seen on the RBI page or in the PDF on 2026-12-13."),
]

NOTE_EMANDATE = "Quoted from the RBI PDF as published on 21 April 2026. Paragraph 2 limits the Framework to recurring transactions using cards / PPI / UPI; the duty quoted here is placed on the issuer."
EMANDATE_SCOPE = " Applies to recurring payments by card, prepaid wallet or UPI."

P = dict  # provision spec
PROVISIONS = [
    P(id="CPA-2019-S2-11", statute_id="CPA-2019", ref="Section 2(11)", title="Deficiency (definition)",
      plain_english="A shortfall in the quality, nature or way a service is delivered, compared with what the law requires or what was promised.",
      src="CPA", q=('(11) "deficiency" means any fault', "in relation to any service"), notes=NOTE_CPA),
    P(id="CPA-2019-S2-46", statute_id="CPA-2019", ref="Section 2(46)", title="Unfair contract (definition, opening words)",
      plain_english="An 'unfair contract' is a contract between a business and a consumer with terms that cause a significant change in the consumer's rights; the Act lists examples.",
      src="CPA", q=('(46) "unfair contract" means a contract between', "having such terms which"),
      notes=NOTE_CPA + " The definition continues on the next Gazette page ('cause significant change in the rights of such consumer, including the following'); the quote stops at the page break."),
    P(id="CPA-2019-S2-46-i", statute_id="CPA-2019", ref="Section 2(46)(i)", title="Unfair contract: excessive security deposits",
      plain_english="Asking for a security deposit that is clearly excessive is one listed example of an unfair contract term.",
      src="CPA", q=("(i) requiring manifestly excessive security deposits", "for the performance of contractual obligations;"), notes=NOTE_CPA),
    P(id="CPA-2019-S2-46-ii", statute_id="CPA-2019", ref="Section 2(46)(ii)", title="Unfair contract: disproportionate penalty",
      plain_english="A penalty for breach that is wholly out of proportion to the loss caused is one listed example of an unfair contract term.",
      src="CPA", q=("(ii) imposing any penalty on the consumer", "to the other party to the contract;"), notes=NOTE_CPA),
    P(id="CPA-2019-S2-46-iv", statute_id="CPA-2019", ref="Section 2(46)(iv)", title="Unfair contract: one-sided termination",
      plain_english="Letting one party end the contract on its own without reasonable cause is one listed example of an unfair contract term.",
      src="CPA", q=("(iv) entitling a party to the contract to terminate such contract unilaterally,", "without reasonable cause;"), notes=NOTE_CPA),
    P(id="CPA-2019-S2-46-vi", statute_id="CPA-2019", ref="Section 2(46)(vi)", title="Unfair contract: unreasonable charge or condition",
      plain_english="Imposing an unreasonable charge, obligation or condition that puts the consumer at a disadvantage is one listed example of an unfair contract term.",
      src="CPA", q=("(vi) imposing on the consumer any unreasonable charge,", "puts such consumer to disadvantage;"), notes=NOTE_CPA),
    P(id="CPA-2019-S2-47", statute_id="CPA-2019", ref="Section 2(47)", title="Unfair trade practice (definition, opening words)",
      plain_english="An 'unfair trade practice' is any unfair method or unfair or deceptive practice used to promote the sale or supply of goods or services; the Act lists examples.",
      src="CPA", q=('(47) "unfair trade practice" means a trade practice which,', "unfair or deceptive practice"), notes=NOTE_CPA),
    P(id="CPA-2019-S17", statute_id="CPA-2019", ref="Section 17", title="Complaints to the Central Authority",
      plain_english="Complaints about unfair trade practices or misleading ads that hurt consumers as a class can be sent, in writing or electronically, to the District Collector, the regional Commissioner or the Central Consumer Protection Authority.",
      src="CPA", q=("17. A complaint relating to violation of consumer rights", "the Commissioner of regional office or the Central Authority."), notes=NOTE_CPA),
    P(id="CPA-2019-S34-1", statute_id="CPA-2019", ref="Section 34(1)", title="District Commission: value limit in the Act",
      plain_english="The Act gives the District Commission complaints up to a set value and lets the government prescribe a different value; the Jurisdiction Rules 2021 do that.",
      src="CPA", q=("34. (1) Subject to the other provisions of this Act, the District Commission shall have jurisdiction", "it may prescribe such other value, as it deems fit."), notes=NOTE_CPA),
    P(id="CPA-2019-S34-2", statute_id="CPA-2019", ref="Section 34(2)", title="Which District Commission (place)",
      plain_english="You file in the District Commission for the area where the business lives, works or has a branch, or (among other options in the Act) where you live or work.",
      src="CPA", q=("(2) A complaint shall be instituted in a District Commission within the local limits of whose jurisdiction,", "ordinarily resides or carries on business or has a branch office or personally works for gain;"), notes=NOTE_CPA + " Only clause (a) is quoted; the other options in s.34(2) are not quoted here."),
    P(id="CPA-2019-S35-1-a", statute_id="CPA-2019", ref="Section 35(1)(a)", title="Who can file: the consumer",
      plain_english="The consumer who bought the goods or service, or who alleges an unfair trade practice, can file a complaint with the District Commission.",
      src="CPA", q=("35. (1) A complaint, in relation to any goods sold or delivered", "who alleges unfair trade practice in respect of such goods or service;"), notes=NOTE_CPA),
    P(id="CPA-2019-S35-1-c", statute_id="CPA-2019", ref="Section 35(1)(c)", title="Who can file: a group of consumers",
      plain_english="Where many consumers have the same interest, one or more of them can file one complaint for all of them, with the Commission's permission.",
      src="CPA", q=("(c) one or more consumers, where there are numerous consumers having the same interest,", "for the benefit of, all consumers so interested;"), notes=NOTE_CPA),
    P(id="CPA-2019-S35-1-proviso", statute_id="CPA-2019", ref="Section 35(1), proviso", title="Electronic filing",
      plain_english="The Act allows complaints to be filed electronically, in the manner set by the rules.",
      src="CPA", q=("Provided that the complaint under this sub-section may be filed electronically", "in such manner as may be prescribed."), notes=NOTE_CPA),
    P(id="CPA-2019-S39-1", statute_id="CPA-2019", ref="Section 39(1)", title="Orders the District Commission can make",
      plain_english="If the complaint is proved, the District Commission can order one or more remedies listed in the Act.",
      src="CPA", q=("39. (1) Where the District Commission is satisfied that", "directing him to do one or more of the following, namely:"), notes=NOTE_CPA),
    P(id="CPA-2019-S47-1-a-ii", statute_id="CPA-2019", ref="Section 47(1)(a)(ii)", title="State Commission: unfair contracts",
      plain_english="Complaints against unfair contracts go to the State Commission when the value paid is up to ten crore rupees.",
      src="CPA", q=("(ii) complaints against unfair contracts, where the value of goods or services paid as consideration does not exceed ten crore rupees;", None), notes=NOTE_CPA + " The Jurisdiction Rules 2021 change the value limits for sub-clause (i) only, not this sub-clause."),
    P(id="CPA-2019-S49-1", statute_id="CPA-2019", ref="Section 49(1)", title="State Commission: complaint procedure and orders",
      plain_english="The State Commission follows the same complaint rules, and can make the same orders, as the District Commission.",
      src="CPA", q=("49. (1) The provisions relating to complaints under sections 35, 36, 37, 38 and 39 shall", "be applicable to the disposal of complaints by the State Commission."), notes=NOTE_CPA),
    P(id="CPA-2019-S49-2", statute_id="CPA-2019", ref="Section 49(2)", title="State Commission can declare unfair terms void",
      plain_english="The State Commission can declare contract terms that are unfair to a consumer to be null and void.",
      src="CPA", q=("the State Commission may also declare any terms of contract, which is unfair to any consumer, to be null and void.", None), notes=NOTE_CPA),
    P(id="CPA-2019-S58-1-a-ii", statute_id="CPA-2019", ref="Section 58(1)(a)(ii)", title="National Commission: unfair contracts",
      plain_english="Complaints against unfair contracts go to the National Commission when the value paid is more than ten crore rupees.",
      src="CPA", q=("(ii) complaints against unfair contracts, where the value of goods or services paid as consideration exceeds ten crore rupees;", None), notes=NOTE_CPA + " The Jurisdiction Rules 2021 change the value limits for sub-clause (i) only, not this sub-clause."),
    P(id="CPA-2019-S59-1", statute_id="CPA-2019", ref="Section 59(1)", title="National Commission: complaint procedure and orders",
      plain_english="The National Commission follows the same complaint rules, and can make the same orders, as the District Commission.",
      src="CPA", q=("59. (1) The provisions relating to complaints under sections 35, 36, 37, 38 and 39 shall", "be applicable to the disposal of complaints by the National Commission."), notes=NOTE_CPA),
    P(id="CPA-2019-S59-2", statute_id="CPA-2019", ref="Section 59(2)", title="National Commission can declare unfair terms void",
      plain_english="The National Commission can declare contract terms that are unfair to a consumer to be null and void.",
      src="CPA", q=("the National Commission may also declare any terms of contract, which is unfair to any consumer to be null and void.", None), notes=NOTE_CPA),
    P(id="CPA-2019-S69-1", statute_id="CPA-2019", ref="Section 69(1)", title="Time limit for complaints",
      plain_english="A Consumer Commission will not admit a complaint filed more than two years after the problem (the cause of action) arose.",
      src="CPA", q=("69. (1) The District Commission, the State Commission or the National Commission shall not admit a complaint", "the cause of action has arisen."), notes=NOTE_CPA),
    P(id="CPA-2019-S69-2", statute_id="CPA-2019", ref="Section 69(2)", title="Late complaints",
      plain_english="A late complaint can still be heard if you show the Commission sufficient cause for the delay.",
      src="CPA", q=("(2) Notwithstanding anything contained in sub-section (1), a complaint may be entertained after the period", "for not filing the complaint within such period:"), notes=NOTE_CPA),
    P(id="CPA-2019-S100", statute_id="CPA-2019", ref="Section 100", title="Act is in addition to other laws",
      plain_english="The Consumer Protection Act adds to other laws; it does not take away from them.",
      src="CPA", q=("100. The provisions of this Act shall be in addition to and not in derogation of the provisions of any other law for the time being in force.", None), notes=NOTE_CPA),
    P(id="JR-2021-R3", statute_id="JURIS-RULES-2021", ref="Rule 3", title="District Commission: up to fifty lakh rupees",
      plain_english="The District Commission hears complaints where the value paid is up to fifty lakh rupees.",
      src="JR", q=("3. Jurisdiction of District Commission", "does not exceed fifty lakh rupees."), notes="Rules as published; later amendments, if any, were not collected."),
    P(id="JR-2021-R4", statute_id="JURIS-RULES-2021", ref="Rule 4", title="State Commission: above fifty lakh, up to two crore",
      plain_english="The State Commission hears complaints where the value paid is above fifty lakh and up to two crore rupees.",
      src="JR", q=("4. Jurisdiction of State Commission", "does not exceed two crore rupees."), notes="Rules as published; later amendments, if any, were not collected."),
    P(id="JR-2021-R5", statute_id="JURIS-RULES-2021", ref="Rule 5", title="National Commission: above two crore",
      plain_english="The National Commission hears complaints where the value paid is above two crore rupees.",
      src="JR", q=("5. Jurisdiction of National Commission", "exceeds two crore rupees."), notes="Rules as published; later amendments, if any, were not collected."),
    P(id="CDRC-2020-R7-1", statute_id="CDRC-RULES-2020", ref="Rule 7(1)", title="Fee for filing a complaint",
      plain_english="A fee, set by a table based on the value of the claim, must accompany a complaint.",
      src="CDRC", q=("7. Fee for making complaints.", "shall be accompanied by a fee, as specified in the table given below,"),
      notes="The fee table in this 2020 text is not reproduced: it uses value bands from before the Jurisdiction Rules 2021, and the 2022 and 2023 Amendment Rules (not collected) may have changed it."),
    P(id="CDRC-2020-R8", statute_id="CDRC-RULES-2020", ref="Rule 8", title="Filing complaints electronically",
      plain_english="Electronic filing applies from the dates and for the kinds of cases that the Commission notifies.",
      src="CDRC", q=("8. Manner of filing complaints electronically.", "for such category of cases as may be notified"), notes="Rules as published in 2020; amendments of 2022 and 2023 not collected."),
    P(id="ECOM-2020-R4-3", statute_id="ECOM-RULES-2020", ref="Rule 4(3)", title="No unfair trade practice by e-commerce entities",
      plain_english="An e-commerce business must not use any unfair trade practice, on its platform or otherwise.",
      src="ECOM", q=("(3) No e-commerce entity shall adopt any unfair trade practice,", "whether in the course of business on its platform or otherwise."), notes=NOTE_ECOM),
    P(id="ECOM-2020-R4-9", statute_id="ECOM-RULES-2020", ref="Rule 4(9)", title="Consent only by an explicit action; no pre-ticked boxes",
      plain_english="An e-commerce business may record your consent to buy something only when you actively give it; pre-ticked boxes do not count.",
      src="ECOM", q=("(9) Every e-commerce entity shall only record the consent of a consumer", "including in the form of pre-ticked checkboxes."), notes=NOTE_ECOM),
    P(id="ECOM-2020-R4-10", statute_id="ECOM-RULES-2020", ref="Rule 4(10)", title="Paying accepted refunds",
      plain_english="An e-commerce business must pay refunds it has accepted within a reasonable time or as the applicable rules require.",
      src="ECOM", q=("(10) Every e-commerce entity shall effect all payments towards accepted refund requests", "or as prescribed under applicable laws."), notes=NOTE_ECOM),
    P(id="ECOM-2020-R4-DP-2026", statute_id="ECOM-RULES-2020", ref="Rule 4 (sub-rule inserted after 4(11) by the 2026 Amendment Rules; number not legible)",
      title="Comply with the Dark Patterns Guidelines; yearly self-audit",
      plain_english="E-commerce businesses must follow the Dark Patterns Guidelines and do a yearly self-audit, displaying a certificate.",
      src="ECOM26", q=("Every e-commerce entity shall comply with the Guidelines for Prevention and Regulation of Dark Patterns, 2023", "a certificate to this effect shall be displayed prominently."),
      notes="Quoted from the E-Commerce (Amendment) Rules, 2026. The sub-rule number and the commencement date are not legible in our extracted text; whether it is in force is unknown. Check the PDF."),
    P(id="DP-2023-C2-1-e", statute_id="DP-GUIDELINES-2023", ref="Clause 2(1)(e)", title="Dark patterns (definition)",
      plain_english="A dark pattern is a design trick in an app or website that misleads you into doing something you did not intend, by undermining your choice.",
      src="DPG", q=("(e) “dark patterns” shall mean any practices or deceptive design pattern", "violation of consumer rights;"), notes="Guidelines as published in 2023."),
    P(id="DP-2023-C4", statute_id="DP-GUIDELINES-2023", ref="Clause 4", title="Prohibition of dark patterns",
      plain_english="No person or platform may use any dark pattern.",
      src="DPG", q=("4. Prohibitions against engaging in dark patterns.", "shall engage in any dark pattern practice."), notes="Guidelines as published in 2023."),
    P(id="DP-2023-C5", statute_id="DP-GUIDELINES-2023", ref="Clause 5", title="Practices listed in Annexure 1",
      plain_english="Using any practice listed in Annexure 1 of the Guidelines counts as using a dark pattern.",
      src="DPG", q=("5. Conditions for dark patterns.", "specified in Annexure 1 of the guidelines."), notes="Guidelines as published in 2023. The Annexure patterns are in dark_patterns.yaml."),
    # ---- CC-13: RBI e-mandate rules for recurring payments
    P(id="RBI-EMANDATE-2026-P6-a", statute_id="RBI-EMANDATE-2026", ref="Paragraph 6(a)", title="Your right under RBI rules: notice before each auto-debit",
      plain_english="Your bank or UPI app must notify you at least 24 hours before each auto-debit. This is your right." + EMANDATE_SCOPE,
      src="EMANDATE", q=("(a) An issuer shall send a pre-transaction notification", "actual charge / debit."), notes=NOTE_EMANDATE + " Paragraph 6(d) exempts FASTag and NCMC auto-replenishment."),
    P(id="RBI-EMANDATE-2026-P4-b", statute_id="RBI-EMANDATE-2026", ref="Paragraph 4(b)", title="Your right under RBI rules: change or withdraw the mandate",
      plain_english="You can change how long an auto-debit mandate lasts, or withdraw it, at any time. Your bank or UPI app must give you a way to do this." + EMANDATE_SCOPE,
      src="EMANDATE", q=("(b) Every e-mandate registered by the issuer shall specify", "at any point of time."), notes=NOTE_EMANDATE + " Paragraph 4(e) requires additional authentication to change or withdraw it."),
    P(id="RBI-EMANDATE-2026-P6-c", statute_id="RBI-EMANDATE-2026", ref="Paragraph 6(c)", title="Your right under RBI rules: opt out of a debit or the mandate",
      plain_english="You can opt out of one auto-debit, or of the whole mandate. Your bank or UPI app must give you a way to do this." + EMANDATE_SCOPE,
      src="EMANDATE", q=("(c) The issuer shall provider a customer", "validated by the issuer using AFA."), notes=NOTE_EMANDATE + " 'provider' is as printed. AFA means additional factor of authentication."),
    # ---- CC-7: grievance officer duties and the contents of a complaint
    P(id="ECOM-2020-R4-4", statute_id="ECOM-RULES-2020", ref="Rule 4(4)", title="Grievance officer must be appointed and displayed",
      plain_english="An e-commerce business must have a way to handle complaints, appoint a grievance officer, and show the officer's name, contact details and designation on its platform.",
      src="ECOM", q=("(4) Every e-commerce entity shall establish an adequate grievance redressal mechanism", "designation of such officer on its platform."),
      notes=NOTE_ECOM + " The 2026 Amendment Rules substitute sub-rules (4) to (7); their new text asks for the grievance officer's contact details to be displayed (first sub-rule number not legible in our text). Whether the 2026 text is in force is unknown."),
    P(id="ECOM-2020-R4-5", statute_id="ECOM-RULES-2020", ref="Rule 4(5)", title="Grievance officer: acknowledge in 48 hours, resolve in one month",
      plain_english="The grievance officer must acknowledge your complaint within forty-eight hours and resolve it within one month of receiving it.",
      src="ECOM", q=("(5) Every e-commerce entity shall ensure that the grievance officer referred to in sub-rule (4)", "within one month from the date of receipt of the complaint."),
      notes="Quoted from the principal Rules (2020). The 2026 Amendment Rules substitute this sub-rule with wording that keeps the 48-hour and one-month periods and adds a copy of the complaint as recorded (node ECOM-2020-R4-5-AMEND-2026). Which version is in force is unknown: the 2026 commencement date is not legible in our text."),
    P(id="ECOM-2020-R4-5-AMEND-2026", statute_id="ECOM-RULES-2020", ref="Rule 4(5) as substituted by the 2026 Amendment Rules (number not legible)",
      title="Grievance officer duties as amended in 2026",
      plain_english="As amended in 2026, the grievance officer must also give you a copy of your complaint as recorded, besides acknowledging it within forty-eight hours and resolving it within one month.",
      src="ECOM26", q=("Every e-commerce entity shall ensure that the grievance officer referred to in sub-rule (4) acknowledges the receipt", "within one month from the date of receipt of the complaint."),
      notes="Quoted from the E-Commerce (Amendment) Rules, 2026. The sub-rule number and the commencement date are not legible in our extracted text; whether it is in force is unknown (KG_GAPS G10)."),
    P(id="PROC-2020-R7-1", statute_id="PROC-REGS-2020", ref="Regulation 7(1)", title="District Commission complaints: number of sets",
      plain_english="A complaint to a District Commission is filed in three sets, plus one more set for each opposite party.",
      src="PROC", q=("(1) Where a Complaint is filed in the District Commission,", "with additional sets equal to the number of opposite parties."),
      notes="Regulations as published in 2020; later amendments, if any, were not collected."),
    P(id="PROC-2020-R7-4", statute_id="PROC-REGS-2020", ref="Regulation 7(4)", title="What a complaint must contain",
      plain_english="A complaint must clearly set out the details of the dispute and the relief asked for, and come with copies of the documents needed to prove the claim.",
      src="PROC", q=("(4) Every complaint shall clearly contain particulars of dispute and the relief claimed", "necessary to prove the claim made in the complaint."),
      notes="Regulations as published in 2020; later amendments, if any, were not collected."),
]

REGULATORS = [
    dict(id="CCPA", name="Central Consumer Protection Authority", kind="authority", site_url="https://ccpa.doca.gov.in/",
         src="CPA", q=("a Central Consumer Protection Authority to be known as the Central Authority to regulate matters relating to violation of rights of consumers,", None), notes=NOTE_CPA),
]

FORUMS = [
    dict(id="district-commission", name="District Consumer Disputes Redressal Commission (District Commission)", forum_type="consumer_commission", level="district",
         how_to_file="File a complaint with the District Commission for the right area [CPA-2019-S34-2]. Electronic filing is allowed where the Commission has notified it [CPA-2019-S35-1-proviso] [CDRC-2020-R8].",
         cost_note="A fee applies, set by the value of your claim [CDRC-2020-R7-1]. We do not show the amount: the fee table we hold may be out of date.",
         steps=["Collect the contract or terms, receipts, payment records and messages.", "Write to the business's grievance officer and keep a copy of your letter and any reply.",
                "Write your complaint: what happened, what you lost, and what you want ordered.", "File it with the Commission for your claim value and area, and pay the fee in the way the Commission accepts."],
         src="JR", q=("3. Jurisdiction of District Commission", "does not exceed fifty lakh rupees."), notes="Value limit from the Jurisdiction Rules 2021."),
    dict(id="state-commission", name="State Consumer Disputes Redressal Commission (State Commission)", forum_type="consumer_commission", level="state",
         how_to_file="File a complaint with the State Commission of your State. Electronic filing is allowed where the Commission has notified it [CPA-2019-S35-1-proviso] [CDRC-2020-R8].",
         cost_note="A fee applies, set by the value of your claim [CDRC-2020-R7-1]. We do not show the amount: the fee table we hold may be out of date.",
         steps=["Collect the contract or terms, receipts, payment records and messages.", "Write to the business's grievance officer and keep a copy of your letter and any reply.",
                "Write your complaint: what happened, what you lost, and what you want ordered.", "File it with the State Commission and pay the fee in the way the Commission accepts."],
         src="JR", q=("4. Jurisdiction of State Commission", "does not exceed two crore rupees."), notes="Value limit from the Jurisdiction Rules 2021 (general complaints); unfair-contract complaints follow CPA s.47(1)(a)(ii)."),
    dict(id="national-commission", name="National Consumer Disputes Redressal Commission (National Commission)", forum_type="consumer_commission", level="national",
         how_to_file="File a complaint with the National Commission. Electronic filing is allowed where the Commission has notified it [CPA-2019-S35-1-proviso] [CDRC-2020-R8].",
         cost_note="A fee applies, set by the value of your claim [CDRC-2020-R7-1]. We do not show the amount: the fee table we hold may be out of date.",
         steps=["Collect the contract or terms, receipts, payment records and messages.", "Write to the business's grievance officer and keep a copy of your letter and any reply.",
                "Write your complaint: what happened, what you lost, and what you want ordered.", "File it with the National Commission and pay the fee in the way the Commission accepts."],
         src="JR", q=("5. Jurisdiction of National Commission", "exceeds two crore rupees."), notes="Value limit from the Jurisdiction Rules 2021 (general complaints); unfair-contract complaints follow CPA s.58(1)(a)(ii)."),
    dict(id="ccpa-complaint", name="Central Consumer Protection Authority (complaints about practices affecting consumers as a class)", forum_type="regulator_complaint", level="n/a",
         how_to_file="Send a complaint in writing or electronically to the District Collector, the Commissioner of the regional office, or the Central Consumer Protection Authority [CPA-2019-S17].",
         link="https://ccpa.doca.gov.in/",
         steps=["Describe the practice and how it affects consumers generally, not only you.", "Attach screenshots, the terms and any messages.", "Send it to one of the authorities named in [CPA-2019-S17]."],
         src="CPA", q=("17. A complaint relating to violation of consumer rights", "the Commissioner of regional office or the Central Authority."), notes=NOTE_CPA),
]

FORUMS.append(dict(
    id="platform-grievance-officer", name="The platform's grievance officer", forum_type="grievance_officer", level="n/a",
    how_to_file="Write to the grievance officer whose name and contact details the platform must display [ECOM-2020-R4-4].",
    steps=["Find the grievance officer's details on the platform (often in the footer, Contact or Help pages).",
           "Send your complaint in writing and keep a copy and proof of sending.",
           "Note the date: the officer has set time limits to acknowledge and resolve it [ECOM-2020-R4-5]."],
    src="ECOM", q=("(4) Every e-commerce entity shall establish an adequate grievance redressal mechanism", "designation of such officer on its platform."),
    notes="Duty to appoint and display the officer, from rule 4(4) of the principal Rules."))

DEADLINES = [
    dict(id="DL-GRIEVANCE-ACK-48H", description="The grievance officer must acknowledge your complaint within forty-eight hours of receiving it.",
         period="PT48H", from_event="receipt of the complaint by the grievance officer", provision_id="ECOM-2020-R4-5",
         src="ECOM", q=("(5) Every e-commerce entity shall ensure that the grievance officer referred to in sub-rule (4)", "within one month from the date of receipt of the complaint."),
         notes="Same period in the 2026 amended wording (ECOM-2020-R4-5-AMEND-2026)."),
    dict(id="DL-GRIEVANCE-REDRESS-1M", description="The grievance officer must resolve your complaint within one month of receiving it.",
         period="P1M", from_event="the date of receipt of the complaint", provision_id="ECOM-2020-R4-5",
         src="ECOM", q=("(5) Every e-commerce entity shall ensure that the grievance officer referred to in sub-rule (4)", "within one month from the date of receipt of the complaint."),
         notes="Same period in the 2026 amended wording (ECOM-2020-R4-5-AMEND-2026)."),
    dict(id="DL-COMPLAINT-2Y", description="File within two years of the date the problem (cause of action) arose; a late complaint needs sufficient cause.",
         period="P2Y", from_event="the date on which the cause of action has arisen", provision_id="CPA-2019-S69-1",
         src="CPA", q=("69. (1) The District Commission, the State Commission or the National Commission shall not admit a complaint", "the cause of action has arisen."), notes=NOTE_CPA),
]

REMEDIES = [
    dict(id="REM-RETURN-PRICE", name="Return of the price or charges paid", plain_english="The business can be ordered to pay back what you paid, with interest.",
         src="CPA", q=("(c) to return to the complainant the price,", "as may be decided;"), notes=NOTE_CPA),
    dict(id="REM-COMPENSATION", name="Compensation for loss or injury", plain_english="The business can be ordered to pay compensation for loss caused by its negligence.",
         src="CPA", q=("(d) to pay such amount as may be awarded by it as compensation to the consumer", "due to the negligence of the opposite party:"), notes=NOTE_CPA),
    dict(id="REM-REMOVE-DEFICIENCY", name="Removal of the deficiency in service", plain_english="The business can be ordered to fix the deficiency in its service.",
         src="CPA", q=("(f) to remove the defects in goods or deficiencies in the services in question;", None), notes=NOTE_CPA),
    dict(id="REM-DISCONTINUE-UTP", name="Stop the unfair trade practice", plain_english="The business can be ordered to stop the unfair trade practice and not repeat it.",
         src="CPA", q=("(g) to discontinue the unfair trade practice or restrictive trade practice", "and not to repeat them;"), notes=NOTE_CPA),
    dict(id="REM-VOID-UNFAIR-TERMS", name="Unfair contract terms declared void", plain_english="A State or National Commission can declare unfair contract terms null and void.",
         src="CPA", q=("the State Commission may also declare any terms of contract, which is unfair to any consumer, to be null and void.", None), notes=NOTE_CPA),
]

# ---------------------------------------------------------------------------------------------- edges
# Quotes for edges are copied from a node spec by id (quote_of=...) or given directly.
GENERAL = [("district-commission", None, 50 * LAKH, "JR-2021-R3"), ("state-commission", 50 * LAKH, 2 * CRORE, "JR-2021-R4"), ("national-commission", 2 * CRORE, None, "JR-2021-R5")]
UNFAIR_CONTRACT = [("state-commission", None, 10 * CRORE, "CPA-2019-S47-1-a-ii"), ("national-commission", 10 * CRORE, None, "CPA-2019-S58-1-a-ii")]
UNFAIR_TERMS = ["CPA-2019-S2-46", "CPA-2019-S2-46-i", "CPA-2019-S2-46-ii", "CPA-2019-S2-46-iv", "CPA-2019-S2-46-vi"]


def edge_specs() -> list[dict]:
    e: list[dict] = []
    for p in PROVISIONS:
        e.append(dict(frm=p["id"], rel="PART_OF", to=p["statute_id"]))
    e.append(dict(frm="DP-GUIDELINES-2023", rel="ADMINISTERED_BY", to="CCPA"))
    for prov in ("CPA-2019-S2-47", "CPA-2019-S2-11", "CPA-2019-S35-1-a", "CPA-2019-S35-1-c",
                 "ECOM-2020-R4-9", "ECOM-2020-R4-10", "ECOM-2020-R4-3"):
        for forum, gt, lte, pid in GENERAL:
            e.append(dict(frm=prov, rel="ENFORCED_IN", to=forum, quote_of=pid, value_limit=dict(gt_inr=gt, lte_inr=lte, provision_id=pid),
                          notes="Complaints by a consumer are heard by the Commission whose value band fits the claim [CPA-2019-S35-1-a]. The E-Commerce Rules are made under the Act; treating a breach as a matter for the Commission is our reading, pending check." if prov.startswith("ECOM") else
                          "Complaints by a consumer are heard by the Commission whose value band fits the claim [CPA-2019-S35-1-a]."))
    e.append(dict(frm="CPA-2019-S2-47", rel="ENFORCED_IN", to="ccpa-complaint", quote_of="CPA-2019-S17"))
    for prov in UNFAIR_TERMS:
        for forum, gt, lte, pid in UNFAIR_CONTRACT:
            e.append(dict(frm=prov, rel="ENFORCED_IN", to=forum, quote_of=pid, value_limit=dict(gt_inr=gt, lte_inr=lte, provision_id=pid)))
    for rem in ("REM-RETURN-PRICE", "REM-COMPENSATION", "REM-REMOVE-DEFICIENCY", "REM-DISCONTINUE-UTP"):
        e.append(dict(frm="district-commission", rel="CAN_ORDER", to=rem, quote_of=rem))
        e.append(dict(frm="state-commission", rel="CAN_ORDER", to=rem, quote_of="CPA-2019-S49-1"))
        e.append(dict(frm="national-commission", rel="CAN_ORDER", to=rem, quote_of="CPA-2019-S59-1"))
    e.append(dict(frm="state-commission", rel="CAN_ORDER", to="REM-VOID-UNFAIR-TERMS", quote_of="CPA-2019-S49-2"))
    e.append(dict(frm="national-commission", rel="CAN_ORDER", to="REM-VOID-UNFAIR-TERMS", quote_of="CPA-2019-S59-2"))
    for f in ("district-commission", "state-commission", "national-commission"):
        e.append(dict(frm=f, rel="SUBJECT_TO", to="DL-COMPLAINT-2Y", quote_of="CPA-2019-S69-1"))
    e.append(dict(frm="DL-COMPLAINT-2Y", rel="DEFINED_BY", to="CPA-2019-S69-1"))
    # CC-7: the grievance officer route
    e.append(dict(frm="ECOM-2020-R4-4", rel="ENFORCED_IN", to="platform-grievance-officer", quote_of="ECOM-2020-R4-4"))
    for dl in ("DL-GRIEVANCE-ACK-48H", "DL-GRIEVANCE-REDRESS-1M"):
        e.append(dict(frm="platform-grievance-officer", rel="SUBJECT_TO", to=dl, quote_of="ECOM-2020-R4-5"))
        e.append(dict(frm=dl, rel="DEFINED_BY", to="ECOM-2020-R4-5"))
    # MAY_ENGAGE: clause type -> provision, only where the quoted text supports it. Rationale says why.
    may = [
        # CC-13: the RBI paragraphs come first because guidance lists laws in this order
        ("auto_renewal_trap", "RBI-EMANDATE-2026-P6-a", "For card, wallet or UPI e-mandates, a debit with no advance notice is what this paragraph addresses."),
        ("auto_renewal_trap", "RBI-EMANDATE-2026-P4-b", "For card, wallet or UPI e-mandates, a term that limits how you can cancel does not replace the issuer's duty to let you withdraw the e-mandate."),
        ("auto_renewal_trap", "RBI-EMANDATE-2026-P6-c", "For card, wallet or UPI e-mandates, you can opt out of a debit or of the e-mandate through the issuer."),
        ("auto_renewal_trap", "CPA-2019-S2-47", "A renewal or charge the consumer did not knowingly agree to can be an unfair or deceptive practice used to sell a service."),
        ("auto_renewal_trap", "ECOM-2020-R4-9", "Consent to buy (including a renewal or add-on) must be explicit; pre-ticked boxes are not consent."),
        ("price_increase_on_renewal", "CPA-2019-S2-46-vi", "A price rise imposed at renewal may be an 'unreasonable charge ... which puts such consumer to disadvantage'; depends on the facts."),
        ("forced_arbitration", "CPA-2019-S100", "The Act adds to other laws; whether an arbitration clause can stop a consumer complaint is not decided by this text alone (Arbitration Act and court rulings not yet collected)."),
        ("forced_arbitration", "CPA-2019-S35-1-a", "The Act gives the consumer the right to file a complaint with a Consumer Commission."),
        ("one_sided_arbitrator", "CPA-2019-S100", "The Act adds to other laws; the rules on who may be an arbitrator are in the Arbitration Act, which we have not collected."),
        ("one_sided_arbitrator", "CPA-2019-S35-1-a", "The Act gives the consumer the right to file a complaint with a Consumer Commission."),
        ("class_action_waiver", "CPA-2019-S35-1-c", "The Act lets one or more consumers file for all consumers with the same interest."),
        ("no_refunds", "ECOM-2020-R4-10", "Refunds that have been accepted must be paid within a reasonable time."),
        ("no_refunds", "CPA-2019-S2-11", "Not giving what was paid for can be a deficiency in service, depending on the facts."),
        ("unilateral_change", "CPA-2019-S2-46", "A term letting the business change the deal on its own can cause 'significant change in the rights of such consumer'; depends on the facts."),
        ("unilateral_change", "CPA-2019-S2-46-vi", "A changed term may impose an unreasonable obligation or condition; depends on the facts."),
        ("account_termination", "CPA-2019-S2-46-iv", "Ending the contract on one side without reasonable cause is a listed example of an unfair term."),
        ("penalty_fee", "CPA-2019-S2-46-ii", "A penalty wholly out of proportion to the loss is a listed example of an unfair term."),
        ("hidden_non_refundable_deposit", "CPA-2019-S2-46-i", "Excessive security deposits are a listed example of an unfair term."),
    ]
    for ct, prov, why in may:
        e.append(dict(frm=ct, rel="MAY_ENGAGE", to=prov, quote_of=prov, rationale=why))
    return e


# ---------------------------------------------------------------------------------------------- build
def _rx(phrase: str) -> str:
    return r"\s+".join(re.escape(t) for t in phrase.split())


def sources() -> dict[str, dict]:
    with INDEX.open(encoding="utf-8", newline="") as fh:
        rows = {r["file"]: r for r in csv.DictReader(fh)}
    out = {}
    for key, fname in SRC.items():
        row = rows[fname]
        text = (ROOT / "legal" / "sources" / "text" / Path(fname).stem / "text.txt").read_text(encoding="utf-8")
        out[key] = {"row": row, "text": text}
    return out


def find_quote(text: str, start: str, end: str | None, what: str) -> str:
    m = re.search(_rx(start), text)
    if not m:
        raise SystemExit(f"{what}: start phrase not found: {start!r}")
    if end is None:
        span = text[m.start():m.end()]
    else:
        e = re.search(_rx(end), text[m.start():])
        if not e:
            raise SystemExit(f"{what}: end phrase not found after start: {end!r}")
        span = text[m.start(): m.start() + e.end()]
    if len(span) > 1500:
        raise SystemExit(f"{what}: quote too long ({len(span)} chars)")
    if HEADER_NOISE.search(span):
        raise SystemExit(f"{what}: quote crosses a Gazette page header; choose a shorter span")
    return span


def provenance(src: dict, quote: str, notes: str) -> dict:
    r = src["row"]
    return {"source_url": r["source_url"], "retrieved_on": r["retrieved_on"], "sha256": r["sha256"], "quote": quote,
            "verified": "pending", "verified_by": "PENDING", "verified_on": None, "notes": notes}


def _keep_review(new: dict, old: dict | None) -> dict:
    if old and old.get("provenance") and new.get("provenance") and old["provenance"].get("quote") == new["provenance"]["quote"]:
        for k in ("verified", "verified_by", "verified_on", "rejected", "review_note"):
            if k in old["provenance"]:
                new["provenance"][k] = old["provenance"][k]
    if old and new.get("rel") == "RELATED_TO" and old.get("status"):
        new["status"] = old["status"]
    return new


def _load_old(name: str, key) -> dict:
    path = KG / name
    if not path.exists():
        return {}
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {key(x): x for x in doc.get("nodes", []) + doc.get("edges", [])}


def build() -> dict[str, dict]:
    src = sources()
    quotes: dict[str, tuple[str, str]] = {}  # node id -> (src key, quote)

    def node(spec: dict, ntype: str, extra: dict) -> dict:
        start, end = spec["q"]
        quote = find_quote(src[spec["src"]]["text"], start, end, spec["id"])
        quotes[spec["id"]] = (spec["src"], quote)
        return {"type": ntype, "id": spec["id"], **extra, "provenance": provenance(src[spec["src"]], quote, spec["notes"])}

    out: dict[str, dict] = {}
    out["statutes.yaml"] = {"nodes": [node(s, "Statute", dict(name=s["name"], short_name=s["short_name"], year=s["year"], kind=s["kind"],
                                                              jurisdiction="india", status=s["status"],
                                                              **({"identifier": s["identifier"]} if "identifier" in s else {}))) for s in STATUTES]}
    out["provisions.yaml"] = {"nodes": [node(p, "Provision", dict(statute_id=p["statute_id"], ref=p["ref"], title=p["title"],
                                                                plain_english=p["plain_english"])) for p in PROVISIONS]}
    out["regulators.yaml"] = {"nodes": [node(r, "Regulator", dict(name=r["name"], kind=r["kind"], site_url=r["site_url"])) for r in REGULATORS]}
    out["forums.yaml"] = {"nodes": [node(f, "Forum", {k: f[k] for k in ("name", "forum_type", "level", "how_to_file", "cost_note", "steps", "link") if k in f})
                                    for f in FORUMS]}
    out["deadlines.yaml"] = {"nodes": [node(d, "Deadline", dict(description=d["description"], period=d["period"], from_event=d["from_event"],
                                                              provision_id=d["provision_id"])) for d in DEADLINES]}
    out["remedies.yaml"] = {"nodes": [node(r, "Remedy", dict(name=r["name"], plain_english=r["plain_english"])) for r in REMEDIES]}
    edges = []
    for e in edge_specs():
        item: dict = {"from": e["frm"], "rel": e["rel"], "to": e["to"]}
        if e.get("value_limit"):
            item["value_limit"] = {k: v for k, v in e["value_limit"].items() if v is not None}
        if e.get("rationale"):
            item["rationale"] = e["rationale"]
        if e.get("quote_of"):
            skey, quote = quotes[e["quote_of"]]
            item["provenance"] = provenance(src[skey], quote, e.get("notes") or f"Quote taken from node {e['quote_of']}.")
        edges.append(item)
    out["edges.yaml"] = {"edges": edges}
    # keep review decisions from the previous build
    for name, doc in out.items():
        def key(x: dict) -> str:
            return x.get("id") or f"{x['from']}|{x['rel']}|{x['to']}"

        old = _load_old(name, key)
        for coll in ("nodes", "edges"):
            if coll in doc:
                doc[coll] = [_keep_review(x, old.get(key(x))) for x in doc[coll]]
    return out


def main() -> None:
    out = build()
    KG.mkdir(parents=True, exist_ok=True)
    header = "# Generated by scripts/v2/build_kg.py from texts in legal/sources/. Do not edit by hand: change the builder and rebuild.\n"
    for name, doc in out.items():
        (KG / name).write_text(header + yaml.safe_dump({"kg_version": KG_VERSION, **doc}, allow_unicode=True, sort_keys=False, width=110),
                               encoding="utf-8")
    (ROOT / "legal" / "kg" / "VERSION").write_text(KG_VERSION + "\n", encoding="utf-8")
    counts = {n: len(d.get("nodes", d.get("edges", []))) for n, d in out.items()}
    print("KG written:", counts)


if __name__ == "__main__":
    main()
