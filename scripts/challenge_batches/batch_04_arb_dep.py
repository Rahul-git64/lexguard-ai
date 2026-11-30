"""Batch 4: disguised_unilateral_arbitration (46) and deposit_forfeiture_subtle (46)."""

from __future__ import annotations

from typing import Any

from scripts.challenge_batches._helpers import (
    FA,
    FAIR,
    HD,
    L,
    make_dir_pair,
    make_inv_group,
    make_mft,
)


def get_items() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []

    # =========================================================================
    # Category 7: disguised_unilateral_arbitration — 46 items (14p, 3g, 9m)
    # =========================================================================
    cat7 = "disguised_unilateral_arbitration"

    items += make_dir_pair(
        cat7, "arb_01", 3,
        "Any grievance arising under this loan agreement shall be referred to a sole arbitrator "
        "empanelled and nominated by the Risk & Governance Secretariat of the Lender.",
        L(FA), "Nomination by Lender's own Risk & Governance Secretariat is unilateral control.",
        "Any grievance arising under this loan agreement shall be referred to a sole arbitrator "
        "appointed by the Delhi International Arbitration Centre under its neutral rules.",
        FAIR, "Neutral appointment by an independent arbitral institution (DIAC) is fair.",
    )
    items += make_dir_pair(
        cat7, "arb_02", 3,
        "To ensure domain familiarity, the sole arbitrator shall be chosen by the Subscriber "
        "from a curated slate of three advocates retained annually by the Telecom Operator.",
        L(FA), "Curated slate of three advocates on the operator's annual retainer violates neutrality.",
        "To ensure domain familiarity, the sole arbitrator shall be mutually agreed by both "
        "parties from the High Court's independent commercial arbitration panel.",
        FAIR, "Mutual selection from the High Court's independent panel is fair.",
    )
    items += make_dir_pair(
        cat7, "arb_03", 3,
        "Should parties fail to concur on an arbitrator within seven days, the Managing Trustee "
        "of the Coaching Institute shall serve as default appointing authority.",
        L(FA), "Short 7-day impasse fallback vesting appointment in the Institute's Managing Trustee.",
        "Should parties fail to concur on an arbitrator within thirty days, either party may "
        "apply to the jurisdictional High Court under Section 11 for neutral appointment.",
        FAIR, "Statutory Section 11 High Court appointment fallback is fair.",
    )
    items += make_dir_pair(
        cat7, "arb_04", 3,
        "All consumer disputes are subject to binding online arbitration administered by an "
        "in-house portal wholly owned by our parent holding company, excluding Consumer Forums.",
        L(FA), "Captive parent-owned ODR portal + exclusion of statutory Consumer Forums.",
        "Consumers may optionally use independent court-recognised mediation or file directly "
        "before the appropriate District Consumer Disputes Redressal Commission.",
        FAIR, "Optional independent mediation preserving Consumer Commission filings is fair.",
    )
    items += make_dir_pair(
        cat7, "arb_05", 2,
        "The Landlord's Chartered Accountant or family solicitor shall act as sole binding "
        "umpire over all security-deposit deductions, with no recourse to the Rent Authority.",
        L(FA), "Appointing Landlord's own CA/solicitor as sole umpire + Rent Authority ouster.",
        "Disputes over security-deposit deductions may be referred by either party to the "
        "statutory Rent Authority or Rent Court having jurisdiction over the premises.",
        FAIR, "Preserving statutory Rent Authority and Rent Court jurisdiction is fair.",
    )
    items += make_dir_pair(
        cat7, "arb_06", 3,
        "Arbitration shall be presided over by a retired banker designated by the Chairperson "
        "of our Parent NBFC, whose award shall bar any RBI Ombudsman complaint.",
        L(FA), "Chairperson of Parent NBFC designating arbitrator + barring RBI Ombudsman.",
        "Arbitration, if mutually elected in writing, shall be conducted by an independent "
        "institutional nominee without affecting your right to approach the RBI Ombudsman.",
        FAIR, "Mutually elected independent arbitration preserving RBI Ombudsman recourse.",
    )
    items += make_dir_pair(
        cat7, "arb_07", 3,
        "Whenever a sole arbitrator vacates office, the Company's Compliance Officer alone "
        "holds exclusive authority to appoint the substitute arbitrator.",
        L(FA), "Exclusive unilateral power to appoint substitute arbitrator held by Company officer.",
        "Whenever a sole arbitrator vacates office, a substitute neutral arbitrator shall be "
        "appointed by mutual written consent or by the arbitral institution's registrar.",
        FAIR, "Substitute appointment by mutual consent or neutral institutional registrar.",
    )
    items += make_dir_pair(
        cat7, "arb_08", 3,
        "Customers waive Section 12(5) Seventh Schedule objections in advance and consent to "
        "adjudication by the Vendor's Vice-President of Operations.",
        L(FA), "Pre-dispute boilerplate purporting to waive Sec. 12(5) for a Company VP.",
        "Every arbitrator appointed hereunder must execute a mandatory disclosure confirming "
        "zero relationship barred under Section 12(5) and the Seventh Schedule.",
        FAIR, "Enforcing Section 12(5) and Seventh Schedule independence disclosures is fair.",
    )
    items += make_dir_pair(
        cat7, "arb_09", 3,
        "Retail disputes over ₹200 wallet recharges must be arbitrated in Singapore under "
        "foreign law at the consumer's upfront cost, waiving Indian Consumer Commissions.",
        L(FA), "Foreign seat + upfront cost barrier + waiver of Indian Consumer Commissions.",
        "Retail disputes over wallet recharges are governed by Indian law and may be filed "
        "before the Consumer Commission nearest the user's residence via e-Daakhil.",
        FAIR, "Domestic law and home-jurisdiction e-Daakhil Consumer Commission access.",
    )
    items += make_dir_pair(
        cat7, "arb_10", 2,
        "The Franchise Advisory Board of the Gym Chain shall nominate the sole arbitrator for "
        "membership refund claims, and members covenant not to approach consumer courts.",
        L(FA), "Gym Chain's own Advisory Board nominating arbitrator + consumer court waiver.",
        "Members with refund grievances may escalate to our Nodal Officer or file directly "
        "before the competent Consumer Commission under the Consumer Protection Act, 2019.",
        FAIR, "Internal nodal escalation without restricting Consumer Commission access.",
    )
    items += make_dir_pair(
        cat7, "arb_11", 3,
        "A three-member tribunal shall hear claims: two arbitrators appointed by the Developer "
        "and one chosen by the Homebuyer from the Developer's approved list, barring RERA.",
        L(FA), "Asymmetric 2-to-1 tribunal stacked by Developer + closed list + RERA waiver.",
        "A three-member tribunal, if mutually chosen, comprises one nominee of each party and "
        "a presiding arbitrator appointed jointly, without prejudice to statutory RERA remedies.",
        FAIR, "Balanced party-appointed tribunal with neutral chair and RERA remedies preserved.",
    )
    items += make_dir_pair(
        cat7, "arb_12", 3,
        "The Hospital's Medical Superintendent shall select a sole arbitrator to adjudicate "
        "billing overcharge claims, excluding all statutory consumer redressal bodies.",
        L(FA), "Hospital's own Medical Superintendent selecting arbitrator + statutory exclusion.",
        "Billing queries are reviewed within seven days by our Patient Desk, while all "
        "statutory remedies before Consumer Commissions and medical councils remain intact.",
        FAIR, "Fast internal billing review preserving all statutory consumer remedies.",
    )
    items += make_dir_pair(
        cat7, "arb_13", 3,
        "Sole authority to constitute the arbitral bench rests with the Marketplace's Trust "
        "& Safety Committee, whose award precludes e-Daakhil consumer filings.",
        L(FA), "Marketplace's internal committee constituting the bench + e-Daakhil bar.",
        "Neutral institutional arbitration at MCIA is available by mutual consent, and buyers "
        "remain free to lodge e-Daakhil consumer complaints at any time.",
        FAIR, "Mutual MCIA option alongside unrestricted e-Daakhil consumer access.",
    )
    items += make_dir_pair(
        cat7, "arb_14", 3,
        "Any fee dispute shall be finally determined by an academic dean appointed by the "
        "University Sponsoring Trust, ousting UGC ombudsman and consumer commissions.",
        L(FA), "Sponsoring Trust appointing an internal dean + ousting UGC & consumer forums.",
        "Students may refer fee grievances to the statutory University Ombudsperson or "
        "competent Consumer Commission without restriction.",
        FAIR, "Unrestricted access to statutory Ombudsperson and Consumer Commission.",
    )

    items += make_inv_group(
        cat7, "arb_g1", 3, L(FA),
        "All three paraphrases disguise unilateral company appointment via an internal committee.",
        [
            "Unresolved subscriber claims shall be adjudicated by a sole arbitrator designated "
            "by the Legal & Secretarial Committee of our Board of Directors.",
            "Our Board of Directors' Legal & Secretarial Committee holds sole authority to "
            "designate the single arbitrator presiding over unresolved subscriber claims.",
            "A single arbitrator named exclusively by the Legal & Secretarial Committee of "
            "our Board shall adjudicate every unresolved subscriber claim.",
        ],
    )
    items += make_inv_group(
        cat7, "arb_g2", 3, L(FA),
        "All three paraphrases restrict selection to a narrow 4-person company-curated panel.",
        [
            "The borrower must pick one arbitrator from a standing panel of four former "
            "executives maintained unilaterally by the Lender.",
            "Arbitrator selection by the borrower is restricted to a closed four-person panel "
            "of former executives curated solely by the Lender.",
            "From a closed roster of four former executives maintained by the Lender, the "
            "borrower is required to choose the sole arbitrator.",
        ],
    )
    items += make_inv_group(
        cat7, "arb_g3", 2, FAIR,
        "All three paraphrases describe neutral institutional appointment preserving consumer courts.",
        [
            "Where arbitration is invoked, the Madras High Court Arbitration Centre appoints "
            "an independent sole arbitrator, and statutory consumer remedies remain unaffected.",
            "An independent sole arbitrator is appointed by the Madras High Court Arbitration "
            "Centre upon invocation, without affecting statutory consumer forum rights.",
            "Statutory consumer forum rights remain fully intact, and any arbitral reference "
            "is heard by an independent sole arbitrator appointed by the Madras High Court "
            "Arbitration Centre.",
        ],
    )

    items += [
        make_mft(
            cat7, 3,
            "The Investor Relations Partner of our Wealth Platform shall nominate a sole "
            "arbitrator from our advisory council to settle brokerage disputes exclusively.",
            L(FA), "Company partner nominating an advisory-council member as exclusive arbitrator.",
        ),
        make_mft(
            cat7, 3,
            "Tenants expressly waive Sections 34 and 40 of the state tenancy statute and "
            "submit exclusively to binding adjudication by the Building Owner's nominee.",
            L(FA), "Explicit waiver of statutory Rent Court sections + Building Owner's nominee.",
        ),
        make_mft(
            cat7, 3,
            "Even for a ₹350 food-delivery refund, customers must bear ₹50,000 institutional "
            "filing deposits upfront and waive District Consumer Commission jurisdiction.",
            L(FA), "Punitive upfront cost barrier paired with Consumer Commission waiver.",
        ),
        make_mft(
            cat7, 3,
            "The Escrow Trustee—a wholly owned subsidiary of the Seller—shall appoint the "
            "sole arbitrator for all buyer warranty claims.",
            L(FA), "Appointment by Seller's wholly owned subsidiary violates Seventh Schedule.",
        ),
        make_mft(
            cat7, 3,
            "Our Chief Grievance Officer's determination is deemed a final arbitral award "
            "under the 1996 Act, barring further Consumer Commission or civil proceedings.",
            L(FA), "Treating an employee's internal decision as a binding award barring courts.",
        ),
        make_mft(
            cat7, 2,
            "Grievances escalated to our Nodal Officer receive a written response within 15 "
            "days, after which you remain free to approach any Consumer Commission or court.",
            FAIR, "Time-bound internal grievance response preserving full court/commission access.",
        ),
        make_mft(
            cat7, 2,
            "Courts at Hyderabad, Telangana shall exercise civil jurisdiction over contractual "
            "claims, subject always to a consumer's statutory right to sue at their residence.",
            FAIR, "Civil jurisdiction clause explicitly subordinate to consumer home-forum rights.",
        ),
        make_mft(
            cat7, 3,
            "Either party may propose three independent retired High Court judges; if no common "
            "name is agreed in 21 days, the High Court appoints an independent sole arbitrator.",
            FAIR, "Symmetric proposal mechanism with statutory High Court appointment fallback.",
        ),
        make_mft(
            cat7, 2,
            "Pre-litigation conciliation under the Consumer Protection Act mediation cell is "
            "encouraged on a voluntary, zero-fee basis without delaying statutory complaints.",
            FAIR, "Voluntary zero-fee statutory consumer mediation is fair.",
        ),
    ]

    # =========================================================================
    # Category 8: deposit_forfeiture_subtle — 46 items (14p, 3g, 9m)
    # =========================================================================
    cat8 = "deposit_forfeiture_subtle"

    items += make_dir_pair(
        cat8, "dep_01", 2,
        "Upon vacating the flat, an amount equivalent to one month's licence fee shall be "
        "compulsorily deducted from the security deposit towards standard emulsion repainting.",
        L(HD), "Compulsory flat 1-month rent repainting deduction regardless of actual condition.",
        "Upon vacating the flat, repainting costs may be deducted from the security deposit "
        "only if walls suffer physical defacement beyond ordinary wear, backed by vendor bills.",
        FAIR, "Deduction strictly for defacement beyond ordinary wear with vendor bills.",
    )
    items += make_dir_pair(
        cat8, "dep_02", 3,
        "The ₹90,000 residential deposit comprises a ₹65,000 refundable tranche and a ₹25,000 "
        "non-refundable 'move-in restoration reserve' retained permanently by the owner.",
        L(HD), "Splitting a residential security deposit to keep ₹25,000 permanently non-refundable.",
        "The entire ₹90,000 residential security deposit is 100% refundable within ten days "
        "of key return, with zero move-in or move-out flat retention.",
        FAIR, "100% refundable deposit within 10 days with zero flat retention is fair.",
    )
    items += make_dir_pair(
        cat8, "dep_03", 3,
        "If the tenant relocates during the 12-month lock-in even after giving 60 days' notice "
        "and finding a replacement tenant, the entire 3-month security deposit stands forfeited.",
        L(HD), "Forfeiting 100% of a 3-month deposit despite notice and zero vacancy loss.",
        "If the tenant relocates during the 12-month lock-in after serving the agreed 30-day "
        "notice or providing an approved replacement tenant, the full security deposit is returned.",
        FAIR, "Returning the deposit when notice is served or vacancy loss is mitigated is fair.",
    )
    items += make_dir_pair(
        cat8, "dep_04", 2,
        "Co-living residents face an automatic ₹8,500 'exit hygiene, mattress steaming, and "
        "key-reprogramming deduction' subtracted from every caution deposit.",
        L(HD), "Mandatory flat ₹8,500 exit deduction untethered from actual damage.",
        "Co-living residents who return keys and leave the room broom-clean suffer zero "
        "hygiene or reprogramming deductions from their caution deposit.",
        FAIR, "Zero flat deductions upon returning keys and broom-clean room is fair.",
    )
    items += make_dir_pair(
        cat8, "dep_05", 3,
        "Should a broadband customer cancel service within 18 months, the ₹4,000 refundable "
        "ONT router security deposit is forfeited even when the router is returned undamaged.",
        L(HD), "Confiscating an undamaged equipment security deposit upon early plan cancellation.",
        "Whenever a broadband customer cancels service and returns the ONT router undamaged "
        "with power adapter, the full ₹4,000 security deposit is refunded in 7 days.",
        FAIR, "Full 7-day refund of router deposit upon undamaged equipment return.",
    )
    items += make_dir_pair(
        cat8, "dep_06", 3,
        "Water-purifier lessees agree that 15% per quarter of their ₹6,000 refundable caution "
        "deposit shall erode as 'depreciation adjustment', leaving ₹0 refundable after 7 quarters.",
        L(HD), "Eroding a 'refundable' caution deposit to zero via routine quarterly depreciation.",
        "Routine filter wear and machine depreciation are borne solely by the lessor; the "
        "entire ₹6,000 caution deposit remains refundable upon device pickup.",
        FAIR, "Lessor bears ordinary depreciation while caution deposit stays 100% refundable.",
    )
    items += make_dir_pair(
        cat8, "dep_07", 3,
        "Delay of more than 48 hours in paying society maintenance entitles the Landlord to "
        "forfeit 50% of the ₹2,00,000 security deposit permanently as liquidated penalty.",
        L(HD), "Forfeiting ₹1,00,000 for a 48-hour payment delay violates Sec. 74 proportionality.",
        "Unpaid society maintenance arrears still outstanding at lease end may be deducted "
        "at exact invoice value from the ₹2,00,000 security deposit.",
        FAIR, "Exact invoice-amount offset of actual unpaid society arrears at lease end.",
    )
    items += make_dir_pair(
        cat8, "dep_08", 2,
        "PG hostel boarders must leave behind ₹10,000 out of their ₹30,000 refundable mess "
        "and room deposit towards 'annual alumni welfare and kitchen amortisation'.",
        L(HD), "Diverting one-third of a refundable PG deposit into mandatory non-refundable funds.",
        "PG hostel boarders receive 100% of their ₹30,000 room and mess deposit back within "
        "seven days of checkout after settling actual mess meal bills.",
        FAIR, "Full deposit return minus actual consumed mess bills within 7 days.",
    )
    items += make_dir_pair(
        cat8, "dep_09", 3,
        "If the Owner sells the apartment mid-tenancy and terminates the lease early, 20% of "
        "the Tenant's security deposit is still deducted for 'handover documentation'.",
        L(HD), "Deducting 20% from tenant's deposit when the owner terminates the lease early.",
        "If the Owner sells the apartment mid-tenancy, 100% of the Tenant's security deposit "
        "either transfers via tripartite receipt to the buyer or is refunded in full prior to sale.",
        FAIR, "Full refund or receipted transfer of 100% deposit upon mid-tenancy sale.",
    )
    items += make_dir_pair(
        cat8, "dep_10", 3,
        "Musical-instrument rental deposits of ₹15,000 carry a mandatory ₹5,000 're-stringing "
        "and workshop inspection retention' even if returned the next week unused.",
        L(HD), "Mandatory one-third deposit retention irrespective of duration or actual wear.",
        "Musical-instrument rental deposits of ₹15,000 are refunded in full upon return, "
        "deducting only replacement cost of broken parts verified during joint inspection.",
        FAIR, "Full refund deducting only jointly verified broken parts is fair.",
    )
    items += make_dir_pair(
        cat8, "dep_11", 3,
        "Failure to claim your refundable coaching library deposit within 14 calendar days "
        "of exam results causes automatic 100% forfeiture to the institute trust.",
        L(HD), "Short 14-day claim window triggering 100% forfeiture of student library deposit.",
        "Unclaimed coaching library deposits are automatically credited via NEFT to the "
        "student's registered bank account within 30 days of course completion.",
        FAIR, "Automatic NEFT refund of library deposits within 30 days is fair.",
    )
    items += make_dir_pair(
        cat8, "dep_12", 2,
        "Every EV battery-swap subscriber forfeits ₹3,500 from their ₹7,000 refundable battery "
        "security deposit upon closing their account as a 'de-provisioning levy'.",
        L(HD), "Confiscating 50% of a battery security deposit merely for closing an account.",
        "Every EV battery-swap subscriber receives 100% of their ₹7,000 battery security "
        "deposit upon returning the intact battery pack at any swap station.",
        FAIR, "100% refund upon returning intact battery pack is fair.",
    )
    items += make_dir_pair(
        cat8, "dep_13", 3,
        "Landlord's oral assessment of wall smudges shall be final and conclusive to forfeit "
        "up to the entire security deposit without sharing bills or photographs.",
        L(HD), "Unilateral unverified forfeiture of entire deposit without bills or photos.",
        "Any proposed damage deduction requires timestamped move-in/move-out photographs and "
        "third-party repair receipts shared with the tenant before settlement.",
        FAIR, "Requiring comparative photos and third-party repair receipts protects tenants.",
    )
    items += make_dir_pair(
        cat8, "dep_14", 3,
        "Wedding-venue caution deposits of ₹1,00,000 suffer a flat ₹30,000 'lawn aeration "
        "and generator standby deduction' even when zero lawn or generator use occurred.",
        L(HD), "Flat ₹30,000 deduction from caution deposit for unused facilities.",
        "Wedding-venue caution deposits of ₹1,00,000 are refunded in full within five days, "
        "less only actual breakage of venue fixtures signed off by both sides.",
        FAIR, "Full 5-day refund minus mutually signed fixture breakage is fair.",
    )

    items += make_inv_group(
        cat8, "dep_g1", 3, L(HD),
        "All three paraphrases mandate a fixed 1-month rent painting cut regardless of wear.",
        [
            "At the end of the tenancy, the landlord will mandatorily deduct one month's rent "
            "from the security deposit for interior painting regardless of wall condition.",
            "Irrespective of how clean the walls remain at move-out, a fixed sum equal to one "
            "month's rent is withheld from the tenant's security deposit towards painting.",
            "One full month's rent is automatically subtracted out of the refundable security "
            "deposit upon vacating for standard painting, even where only normal wear exists.",
        ],
    )
    items += make_inv_group(
        cat8, "dep_g2", 3, L(HD),
        "All three paraphrases impose 100% deposit confiscation for early lock-in departure.",
        [
            "Vacating the apartment prior to completing the 11-month lock-in forfeits 100% "
            "of the security deposit automatically, regardless of whether a new tenant moves in.",
            "The entire security deposit stands confiscated automatically if the licensee exits "
            "during the 11-month lock-in period, even if the flat is re-let immediately.",
            "Early exit within the 11-month lock-in results in total forfeiture of the security "
            "deposit without regard to actual vacancy loss.",
        ],
    )
    items += make_inv_group(
        cat8, "dep_g3", 2, FAIR,
        "All three paraphrases restrict deposit deductions to documented non-wear damage.",
        [
            "The security deposit is refunded within ten days of handover after deducting only "
            "unpaid utility arrears and receipted repairs for damage beyond fair wear and tear.",
            "Within ten days of key handover, we return your security deposit minus actual "
            "utility arrears and bill-supported repairs exceeding ordinary wear and tear.",
            "Only unpaid utility bills and invoice-backed physical damage beyond normal wear "
            "and tear may be deducted before your security deposit is refunded within ten days.",
        ],
    )

    items += [
        make_mft(
            cat8, 3,
            "Solar-rooftop lessees forfeit their entire ₹50,000 security deposit if municipal "
            "tree shade reduces panel output, even without lessee fault.",
            L(HD), "Forfeiting a ₹50,000 deposit for external municipal shade without fault.",
        ),
        make_mft(
            cat8, 3,
            "Medical-oxygen concentrator rentals deduct a mandatory ₹3,000 'sterilisation "
            "forfeiture' out of the ₹10,000 refundable caution deposit on every return.",
            L(HD), "Mandatory 30% forfeiture out of a refundable medical-equipment deposit.",
        ),
        make_mft(
            cat8, 3,
            "Token booking deposits of ₹20,000 paid to reserve a studio flat become 100% "
            "non-refundable the instant paid, even if the landlord's title deed fails verification.",
            L(HD), "Retaining token deposit when landlord's own title verification fails.",
        ),
        make_mft(
            cat8, 3,
            "Clubhouse locker caution money of ₹5,000 is converted automatically into non-"
            "refundable store credit expiring in 7 days when you surrender the locker key.",
            L(HD), "Refusing cash refund of caution money by converting it into expiring credit.",
        ),
        make_mft(
            cat8, 3,
            "Tenants keeping an indoor potted plant forfeit 25% of their ₹1,20,000 security "
            "deposit automatically for 'balcony moisture risk' despite zero tile staining.",
            L(HD), "Arbitrary ₹30,000 deposit penalty despite zero actual damage.",
        ),
        make_mft(
            cat8, 2,
            "Consumable printer ink cartridges opened by the customer are non-refundable, "
            "whereas the ₹8,000 office-printer security deposit is 100% refundable upon pickup.",
            FAIR, "Consumed ink is a goods sale; equipment security deposit remains 100% refundable.",
        ),
        make_mft(
            cat8, 2,
            "If a tenant vacates after giving only 10 days' notice instead of the agreed 30 "
            "days, 20 days' proportionate rent is adjusted from the deposit and the rest refunded.",
            FAIR, "Proportionate unserved notice-period rent adjustment with balance refunded.",
        ),
        make_mft(
            cat8, 2,
            "Joint move-in and move-out checklists signed by landlord and tenant govern all "
            "fixture checks, and minor picture-hook holes count as fair wear and tear.",
            FAIR, "Joint checklists treating minor nail holes as fair wear and tear.",
        ),
        make_mft(
            cat8, 2,
            "Delay by the landlord beyond 15 days in returning an undisputed security deposit "
            "carries 12% per annum interest payable to the outgoing tenant.",
            FAIR, "Tenant-protective interest obligation on late deposit refunds is fair.",
        ),
    ]

    return items
