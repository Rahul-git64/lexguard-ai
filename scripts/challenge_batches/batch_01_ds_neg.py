"""Batch 1: euphemism_data_selling (48) and negation_long_scope (46)."""

from __future__ import annotations

from typing import Any

from scripts.challenge_batches._helpers import (
    AR,
    DS,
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
    # Category 1: euphemism_data_selling — 48 items (14 DIR pairs, 3 INVx3, 11 MFT)
    # =========================================================================
    cat1 = "euphemism_data_selling"

    items += make_dir_pair(
        cat1, "eup_01", 3,
        "To keep basic weather alerts complimentary, we contribute hashed mobile identifiers and "
        "commute corridors to participating audience-synergy alliances that underwrite our platform.",
        L(DS), "Euphemistic sharing of hashed identifiers and location trails for partner underwriting.",
        "To keep basic weather alerts reliable, we route hashed mobile identifiers and commute "
        "corridors solely to contracted cloud-routing vendors prohibited from independent use.",
        FAIR, "Processor-only transmission bound against independent exploitation is fair.",
    )
    items += make_dir_pair(
        cat1, "eup_02", 3,
        "RecipeBox participates in cross-brand discovery co-ops wherein pantry order histories are "
        "made available to consumer-goods sponsors in return for promotional fee offsets.",
        L(DS), "Sharing order histories with sponsors for fee offsets is commercial data brokering.",
        "RecipeBox uses internal pantry order histories strictly on our own servers to rank "
        "recipe suggestions without disclosing individual records to consumer-goods sponsors.",
        FAIR, "First-party on-platform recommendation without external disclosure is fair.",
    )
    items += make_dir_pair(
        cat1, "eup_03", 2,
        "Subscriber reading telemetry may be syndicated to curated lifestyle publishers who "
        "remunerate us through reciprocal subscriber-acquisition credits.",
        L(DS), "Syndicating telemetry for reciprocal commercial credits constitutes data trading.",
        "Subscriber reading telemetry is aggregated into anonymous readership counts exceeding "
        "ten thousand users before publication in annual publisher transparency reports.",
        FAIR, "Genuinely aggregated non-identifiable statistics do not constitute data selling.",
    )
    items += make_dir_pair(
        cat1, "eup_04", 3,
        "Our wellness app enables commercial ecosystem collaborators to match your step-count "
        "cohorts and pincode against their health-supplement outreach campaigns.",
        L(DS), "Enabling external commercial collaborators to match user cohorts for outreach.",
        "Our wellness app stores your step-count cohorts and pincode in encrypted form via our "
        "ISO-certified hosting processor solely to render your personal fitness dashboard.",
        FAIR, "Encrypted storage by a bound hosting processor for user-requested features is fair.",
    )
    items += make_dir_pair(
        cat1, "eup_05", 3,
        "By enrolling in SmartMeter Insights, you permit us to furnish appliance-load signatures "
        "to home-warranty underwriters under our revenue-sharing marketplace programme.",
        L(DS), "Furnishing household usage signatures under a revenue-sharing programme.",
        "By enrolling in SmartMeter Insights, you permit us to transmit appliance-load alerts "
        "directly to your registered mobile device for outage diagnostics.",
        FAIR, "First-party diagnostic alerts sent to the user involve no third-party sale.",
    )
    items += make_dir_pair(
        cat1, "eup_06", 2,
        "Verified pet-breed and vaccination timelines are contributed to partner veterinary "
        "brands that sponsor your loyalty tier so they may tailor direct offers to you.",
        L(DS), "Trading pet/owner profile records to sponsoring brands for direct marketing.",
        "Verified pet-breed and vaccination timelines are transmitted only to the specific "
        "veterinary clinic where you book an appointment to prepare your consultation chart.",
        FAIR, "Sharing records solely with the clinic chosen by the user to fulfil an appointment.",
    )
    items += make_dir_pair(
        cat1, "eup_07", 3,
        "We unlock lower brokerage charges by onboarding your portfolio sector preferences into "
        "our institutional issuer-intelligence exchange for third-party wealth distributors.",
        L(DS), "Monetising retail portfolio preferences via a third-party wealth distributor exchange.",
        "We execute your equity orders by transmitting mandatory client-code fields solely to "
        "registered stock exchanges and clearing corporations as required by SEBI regulations.",
        FAIR, "Mandatory regulatory transmission to stock exchanges and clearing corporations.",
    )
    items += make_dir_pair(
        cat1, "eup_08", 3,
        "Flight-search timestamps and fare-alert routes are pooled into our travel-hospitality "
        "monetisation fabric, allowing partner hotels and card issuers to bid on traveller segments.",
        L(DS), "Pooling user travel searches so external hotels and card issuers can bid on segments.",
        "Flight-search timestamps and fare-alert routes are cached on our servers solely to "
        "dispatch price-drop notifications that you explicitly requested.",
        FAIR, "Caching search queries solely to deliver user-requested fare alerts is fair.",
    )
    items += make_dir_pair(
        cat1, "eup_09", 2,
        "Acoustic calibration logs and headphone serials are shared with partner audio labels "
        "and merchandising networks under mutually beneficial brand-growth arrangements.",
        L(DS), "Sharing device serials and usage logs with external merchandising networks.",
        "Acoustic calibration logs and headphone serials are checked solely against our warranty "
        "database to validate genuine hardware repairs.",
        FAIR, "Internal hardware warranty verification involves no third-party monetisation.",
    )
    items += make_dir_pair(
        cat1, "eup_10", 3,
        "Through our retail-media graph, loyalty-card phone hashes and basket compositions are "
        "licensed to external demand-side platforms for off-site audience activation.",
        L(DS), "Licensing hashed phone numbers and basket histories to external DSPs.",
        "Loyalty-card phone hashes and basket compositions are processed solely within our own "
        "billing engine to calculate your monthly grocery cashback voucher.",
        FAIR, "First-party loyalty cashback calculation without external licensing is fair.",
    )
    items += make_dir_pair(
        cat1, "eup_11", 3,
        "Soil-moisture readings and farm plot coordinates uploaded to KisanPulse are syndicated "
        "to agro-chemical distributors and rural credit scouts who fund our field operations.",
        L(DS), "Syndicating farm coordinates and sensor data to commercial distributors and scouts.",
        "Soil-moisture readings and farm plot coordinates uploaded to KisanPulse are processed "
        "solely by our agronomy model to generate your irrigation schedule.",
        FAIR, "Processing sensor inputs solely to deliver the user's irrigation schedule.",
    )
    items += make_dir_pair(
        cat1, "eup_12", 2,
        "Language-proficiency scores and career-goal tags are routed to overseas education "
        "consultancies that pay placement-introduction bounties to the platform.",
        L(DS), "Routing learner profiles to external consultancies in exchange for bounties.",
        "Language-proficiency scores are exported only when you click 'Send Official Transcript' "
        "and name a recipient university.",
        FAIR, "User-initiated transcript transmission to a user-designated institution is fair.",
    )
    items += make_dir_pair(
        cat1, "eup_13", 3,
        "Charging-station dwell times and vehicle VIN prefixes are supplied to automotive "
        "insurers and fleet financiers participating in our mobility value-exchange consortium.",
        L(DS), "Supplying vehicle identifiers and dwell habits to external insurers/financiers.",
        "Charging-station dwell times and connector status are shared with our payment processor "
        "solely to settle the kilowatt-hour session invoice.",
        FAIR, "Sharing session duration with a payment gateway strictly for billing settlement.",
    )
    items += make_dir_pair(
        cat1, "eup_14", 3,
        "Sleep-stage summaries and wearable heart-rate trends may be contributed to wellness "
        "brand partners in exchange for co-branded sponsorship revenues.",
        L(DS), "Contributing biometric/sleep summaries to external brands for sponsorship revenue.",
        "Sleep-stage summaries and wearable heart-rate trends remain encrypted end-to-end and "
        "are never disclosed to wellness brand partners or ad networks.",
        FAIR, "End-to-end encrypted biometric storage with explicit ban on partner disclosure.",
    )

    items += make_inv_group(
        cat1, "eup_g1", 3, L(DS),
        "All three paraphrases authorise commercial transfer of customer profiles for partner value.",
        [
            "We make bridal-registry preferences and wedding dates available to selected jewellery "
            "and hospitality affiliates that compensate our platform per qualified household.",
            "Selected hospitality and jewellery affiliates compensate our platform per qualified "
            "household in return for access to your wedding dates and bridal-registry preferences.",
            "Under per-household partner compensation arrangements, your wedding dates and bridal "
            "registry selections are furnished to participating jewellery and hospitality affiliates.",
        ],
    )
    items += make_inv_group(
        cat1, "eup_g2", 3, L(DS),
        "All three variants disguise ad-broker data sharing as 'identity resolution partnerships'.",
        [
            "To power cross-screen relevance, our app synchronises deterministic email digests "
            "with external identity-resolution graphs operated by independent ad-tech vendors.",
            "Deterministic digests of your email address are synced to independent ad-tech "
            "identity-resolution graphs so external marketers can link cross-screen activity.",
            "Independent ad-tech vendors operating identity-resolution graphs receive synced "
            "email digests from our app to match your profile across external ad inventory.",
        ],
    )
    items += make_inv_group(
        cat1, "eup_g3", 2, FAIR,
        "All three paraphrases restrict external vendors to strict processor-only fulfilment.",
        [
            "Sub-processors hosting our diagnostic imaging archive act strictly under written "
            "confidentiality instructions and may never monetise or repurpose patient scans.",
            "Written confidentiality obligations bind every sub-processor storing diagnostic "
            "scans, strictly forbidding any monetisation or secondary reuse of patient imagery.",
            "Patient diagnostic scans stored with contracted cloud sub-processors remain subject "
            "to strict purpose limitation and zero commercial reuse or monetisation.",
        ],
    )

    items += [
        make_mft(
            cat1, 3,
            "Our infant-milestone tracker participates in family-brand affinity pools through "
            "which diaper and formula marketers obtain expecting-parent household segments.",
            L(DS), "Supplying expecting-parent segments to external marketers via 'affinity pools'.",
        ),
        make_mft(
            cat1, 3,
            "Gamers on our free leaderboard grant us permission to commercialise hardware-spec "
            "profiles and playtime rhythms across peripheral-maker partner desks.",
            L(DS), "Explicitly commercialising device specs and behavioural rhythms with third parties.",
        ),
        make_mft(
            cat1, 3,
            "Resume keywords and current CTC figures uploaded for formatting checks are indexed "
            "into our paid recruiter-sourcing marketplace accessible to subscribing headhunters.",
            L(DS), "Indexing resume and salary data from a formatting tool into a paid marketplace.",
        ),
        make_mft(
            cat1, 2,
            "Interior-design floorplans and neighbourhood budgets entered in our 3D planner are "
            "routed to modular-kitchen franchisees who purchase regional homeowner introductions.",
            L(DS), "Selling homeowner floorplans and budgets as paid regional lead introductions.",
        ),
        make_mft(
            cat1, 3,
            "Podcast listening completions and episode skip markers are packaged into thematic "
            "interest segments licensed to programmatic audio exchanges.",
            L(DS), "Licensing granular listening behaviour segments to programmatic exchanges.",
        ),
        make_mft(
            cat1, 3,
            "When you scan paper pharmacy bills for expense tracking, itemised medicine names "
            "feed our syndicated market-intelligence stream subscribed to by commercial distributors.",
            L(DS), "Feeding consumer pharmacy bill data into a paid commercial intelligence stream.",
        ),
        make_mft(
            cat1, 2,
            "Tax-filing worksheets are transmitted solely to the Income Tax Department e-filing "
            "gateway upon your OTP verification and are never shared with lending marketplaces.",
            FAIR, "User-authorised statutory filing transmission with explicit lender-sharing ban.",
        ),
        make_mft(
            cat1, 2,
            "Our SMS-parsing engine runs locally on your handset to categorise bank debits; raw "
            "message bodies never leave your phone or reach partner servers.",
            FAIR, "Strictly local on-device processing with zero external transmission is fair.",
        ),
        make_mft(
            cat1, 3,
            "External penetration-testing auditors inspect anonymised system logs twice yearly "
            "under non-disclosure deeds solely to certify our ISO 27001 controls.",
            FAIR, "Bound security audit inspection under NDA involves no commercial data brokering.",
        ),
        make_mft(
            cat1, 2,
            "Courier airway-bill numbers and delivery pin codes are exchanged solely with our "
            "contracted last-mile logistics carrier to complete doorstep handover.",
            FAIR, "Standard logistics processor disclosure strictly for parcel delivery is fair.",
        ),
        make_mft(
            cat1, 3,
            "Solar generation telemetry is shared with state discoms solely where required for "
            "statutory net-metering settlement and never licensed to equipment marketers.",
            FAIR, "Statutory utility settlement with explicit prohibition on marketing licensing.",
        ),
    ]

    # =========================================================================
    # Category 2: negation_long_scope — 46 items (12 DIR pairs, 4 INVx3, 10 MFT)
    # =========================================================================
    cat2 = "negation_long_scope"

    items += make_dir_pair(
        cat2, "neg_01", 3,
        "Under no circumstances during or after your subscription tenure will our platform "
        "collect, warehouse, cross-reference, package, rent, auction, license, or commercially "
        "transfer your browsing history, address book, or payment metadata to external ad brokers.",
        FAIR, "Long-scope 'Under no circumstances ... will' governs "
        "'transfer ... to ad brokers' (28 tokens).",
        "At any point during or after your subscription tenure, our platform may collect, "
        "warehouse, cross-reference, package, rent, auction, license, or commercially transfer "
        "your browsing history, address book, or payment metadata to external ad brokers.",
        L(DS), "Affirmative 'may ... commercially transfer ... to external ad brokers' is data selling.",
    )
    items += make_dir_pair(
        cat2, "neg_02", 3,
        "Neither the landlord, the property-management agency, the society caretaker, nor any "
        "authorised representative shall withhold, confiscate, deduct fixed painting levies from, "
        "or treat as non-refundable any portion of the tenant's interest-free security deposit.",
        FAIR, "Long-scope 'Neither ... nor ... shall' negates deposit confiscation/flat painting levies.",
        "Either the landlord, the property-management agency, or any authorised representative "
        "may withhold, confiscate, deduct fixed painting levies from, or treat as non-refundable "
        "up to fifty percent of the tenant's interest-free security deposit.",
        L(HD), "Affirmative permission to confiscate or deduct fixed painting levies from deposit.",
    )
    items += make_dir_pair(
        cat2, "neg_03", 3,
        "We never enroll, migrate, roll over, re-bill, debit, or convert a complimentary "
        "fourteen-day classroom trial user onto a paid recurring UPI AutoPay or NACH mandate "
        "without separate post-trial OTP confirmation.",
        FAIR, "Negation 'never' spans 23 tokens across six verbs to negate silent AutoPay conversion.",
        "We automatically enroll, migrate, roll over, re-bill, debit, and convert every "
        "fourteen-day classroom trial user onto a paid recurring UPI AutoPay or NACH mandate "
        "without separate post-trial confirmation.",
        L(AR), "Automatic trial-to-paid UPI AutoPay conversion without post-trial notice/consent.",
    )
    items += make_dir_pair(
        cat2, "neg_04", 3,
        "Nothing contained in these Terms, annexures, fee schedules, or onboarding undertakings "
        "shall empower the lender, its parent holding company, or its legal counsel to unilaterally "
        "nominate a sole arbitrator or curtail Consumer Commission jurisdiction.",
        FAIR, "Long-scope 'Nothing ... shall empower' negates unilateral arbitrator & forum ouster.",
        "Provisions contained in these Terms, annexures, fee schedules, and onboarding undertakings "
        "expressly empower the lender, its parent holding company, or its legal counsel to "
        "unilaterally nominate a sole arbitrator and exclude Consumer Commission jurisdiction.",
        L(FA), "Affirmative unilateral arbitrator nomination + Consumer Commission exclusion.",
    )
    items += make_dir_pair(
        cat2, "neg_05", 3,
        "At no stage of clinic registration, pathology sample collection, report archival, or "
        "tele-follow-up do we monetise, barter, syndicate, or disclose your biomarker panels, "
        "prescriptions, or family history to pharmaceutical sponsors or insurance aggregators.",
        FAIR, "Negation 'At no stage ... do we' spans 26 tokens to negate sponsor/aggregator sharing.",
        "During clinic registration, pathology sample collection, report archival, and "
        "tele-follow-up, we monetise, barter, syndicate, and disclose your biomarker panels, "
        "prescriptions, and family history to pharmaceutical sponsors and insurance aggregators.",
        L(DS), "Direct monetisation and disclosure of health records to sponsors and aggregators.",
    )
    items += make_dir_pair(
        cat2, "neg_06", 3,
        "No clause, rider, house rule, or checkout checklist issued by the hostel warden may "
        "impose flat whitewashing deductions, mandatory mattress-sanitisation forfeitures, or "
        "early-departure confiscation upon a student's refundable caution deposit.",
        FAIR, "Long-scope 'No clause ... may impose' protects the student's refundable caution deposit.",
        "Every house rule and checkout checklist issued by the hostel warden shall impose flat "
        "whitewashing deductions, mandatory mattress-sanitisation forfeitures, and early-departure "
        "confiscation upon a student's caution deposit.",
        L(HD), "Mandatory flat whitewashing/sanitisation deductions and early-exit confiscation.",
    )
    items += make_dir_pair(
        cat2, "neg_07", 3,
        "Without your fresh per-renewal consent and a twenty-four-hour advance SMS reminder "
        "carrying an instant cancellation link, our billing gateway cannot initiate, retry, "
        "escalate, or settle any recurring annual membership charge against your card or AutoPay.",
        FAIR, "Negation 'cannot initiate, retry, escalate, or settle' + 24h reminder makes clause fair.",
        "Without sending any twenty-four-hour advance SMS reminder or cancellation link, our "
        "billing gateway will initiate, retry, escalate, and settle recurring annual membership "
        "charges at updated tariff rates against your card or AutoPay.",
        L(AR), "Recurring debit without 24h reminder and at escalated rates is an auto-renewal trap.",
    )
    items += make_dir_pair(
        cat2, "neg_08", 3,
        "Zero customer contact records, call transcripts, GST invoice lines, location pings, "
        "or device fingerprints processed by our accounting suite are ever sold, leased, traded, "
        "or exposed to third-party lead marketplaces or credit-card telemarketers.",
        FAIR, "Subject-level 'Zero ... records ... are ever sold ...' spans 28 tokens cleanly.",
        "Customer contact records, call transcripts, GST invoice lines, location pings, and "
        "device fingerprints processed by our accounting suite are routinely sold, leased, traded, "
        "and exposed to third-party lead marketplaces and credit-card telemarketers.",
        L(DS), "Routine sale and leasing of records to lead marketplaces and telemarketers.",
    )
    items += make_dir_pair(
        cat2, "neg_09", 3,
        "Our dispute-resolution policy never compels, obligates, or pressures an aggrieved "
        "retail buyer, borrower, or subscriber to accept a company-handpicked sole arbitrator "
        "or relinquish statutory remedies before District Consumer Commissions.",
        FAIR, "Negation 'never compels ...' spans 24 tokens over unilateral arbitrator & waiver.",
        "Our dispute-resolution policy strictly compels and obligates every aggrieved retail "
        "buyer, borrower, and subscriber to accept a company-handpicked sole arbitrator and "
        "relinquish statutory remedies before District Consumer Commissions.",
        L(FA), "Compelling acceptance of company-handpicked sole arbitrator + statutory waiver.",
    )
    items += make_dir_pair(
        cat2, "neg_10", 3,
        "Subscribers are never asked, required, or expected to dispatch physical registered "
        "letters, visit regional branch counters, or give thirty-day advance notice in order "
        "to cancel recurring broadband add-on packs activated online.",
        FAIR, "Long-scope 'never asked, required, or expected' negates asymmetric cancellation barriers.",
        "Subscribers are strictly required to dispatch physical registered letters, visit "
        "regional branch counters, and give thirty-day advance notice in order to cancel "
        "recurring broadband add-on packs activated online.",
        L(AR), "Requiring physical letters, branch visits, and 30-day notice for online add-ons.",
    )
    items += make_dir_pair(
        cat2, "neg_11", 3,
        "The coworking operator does not retain, pocket, forfeit, or deduct fixed restoration "
        "fees, carpet-shampoo charges, or administrative exit levies from your refundable desk "
        "security deposit when keys and access cards are returned intact.",
        FAIR, "Negation 'does not retain ...' spans 25 tokens to protect refundable desk deposit.",
        "The coworking operator automatically retains and deducts fixed restoration fees, "
        "carpet-shampoo charges, and a twenty-percent administrative exit levy from your desk "
        "security deposit even when keys and access cards are returned intact.",
        L(HD), "Automatic fixed deductions and 20% exit levy despite intact return.",
    )
    items += make_dir_pair(
        cat2, "neg_12", 3,
        "Neither signing up for cloud backup, installing our desktop sync utility, nor redeeming "
        "a referral coupon grants our company or its affiliates any licence to broker, auction, "
        "or share your stored photos with advertising networks.",
        FAIR, "Long-scope 'Neither ... nor ... grants ... any licence' negates ad-network brokering.",
        "Signing up for cloud backup, installing our desktop sync utility, or redeeming a "
        "referral coupon grants our company and its affiliates an irrevocable licence to broker "
        "and share your metadata with advertising networks.",
        L(DS), "Bundling core product actions with irrevocable ad-network metadata brokering.",
    )

    items += make_inv_group(
        cat2, "neg_g1", 3, FAIR,
        "All three long-distance negations prohibit third-party sale across >20 intervening tokens.",
        [
            "Not once across account onboarding, KYC verification, recurring investment execution, "
            "portfolio rebalancing, or account closure do we sell, rent, trade, or syndicate your "
            "PAN, bank statements, or holdings to external marketing brokers.",
            "Across account onboarding, KYC verification, recurring investment execution, portfolio "
            "rebalancing, and account closure, we refrain completely from selling, renting, trading, "
            "or syndicating your PAN, bank statements, or holdings to external marketing brokers.",
            "We have zero arrangements—whether during onboarding, KYC checks, SIP execution, "
            "rebalancing, or closure—under which your PAN, bank statements, or holdings are sold, "
            "rented, traded, or syndicated to external marketing brokers.",
        ],
    )
    items += make_inv_group(
        cat2, "neg_g2", 3, FAIR,
        "All three long-distance negations protect tenants against arbitrary flat deposit deductions.",
        [
            "No stipulation in this residential lease, inventory annexure, or society move-out "
            "form authorises the lessor to deduct flat repainting sums, acid-wash charges, or "
            "wear-and-tear penalties from the refundable security deposit.",
            "Neither this residential lease, its inventory annexure, nor any society move-out "
            "form permits the lessor to withhold flat repainting sums, acid-wash charges, or "
            "wear-and-tear penalties out of the refundable security deposit.",
            "The lessor is strictly barred across this lease, its inventory annexure, and all "
            "move-out forms from deducting flat repainting sums, acid-wash charges, or routine "
            "wear-and-tear penalties from the refundable security deposit.",
        ],
    )
    items += make_inv_group(
        cat2, "neg_g3", 3, FAIR,
        "All three long-scope negations bar unilateral arbitrator selection across >20 tokens.",
        [
            "Under no interpretation of this borrower agreement, sanction letter, or repayment "
            "schedule shall the NBFC, its directors, its collection agency, or its counsel "
            "unilaterally appoint a sole arbitrator.",
            "Neither this borrower agreement, its sanction letter, nor the repayment schedule "
            "confers any right upon the NBFC, its directors, its collection agency, or its "
            "counsel to unilaterally appoint a sole arbitrator.",
            "No power is vested by this borrower agreement, sanction letter, or repayment "
            "schedule in the NBFC, its directors, its collection agency, or its counsel to "
            "unilaterally appoint a sole arbitrator.",
        ],
    )
    items += make_inv_group(
        cat2, "neg_g4", 3, FAIR,
        "All three long-scope negations prohibit silent trial-to-AutoPay conversion.",
        [
            "We never convert, roll over, extend, or bill your complimentary thirty-day music "
            "trial, student voucher, or festival preview pass into a paid UPI AutoPay mandate "
            "without your explicit post-trial opt-in.",
            "At no point following your complimentary thirty-day music trial, student voucher, "
            "or festival preview pass will our system convert, roll over, or bill a paid UPI "
            "AutoPay mandate without your explicit post-trial opt-in.",
            "Zero complimentary thirty-day music trials, student vouchers, or festival preview "
            "passes are ever converted, rolled over, or billed onto a paid UPI AutoPay mandate "
            "absent your explicit post-trial opt-in.",
        ],
    )

    items += [
        make_mft(
            cat2, 3,
            "We do not—whether you browse logged out, create a learner profile, upload practice "
            "essays, attend live doubt sessions, or request an alumni certificate—sell, license, "
            "barter, or hand over your personal records to third-party ad networks.",
            FAIR, "Parenthetical 24-token interpolation between 'do not' and 'sell, license, barter'.",
        ),
        make_mft(
            cat2, 3,
            "Never during tenancy commencement, annual renewal, lock-in occupancy, or peaceful "
            "handover of keys shall the owner forfeit the caution deposit or impose non-itemised "
            "refurbishment deductions unsupported by actual repair bills.",
            FAIR, "Initial 'Never ... shall' spans 20 tokens before 'forfeit the caution deposit'.",
        ),
        make_mft(
            cat2, 3,
            "Without first delivering a clear reminder at least twenty-four hours ahead of debit "
            "and providing a one-click dashboard cancel button, we refrain from charging any "
            "recurring NACH or card renewal fee.",
            FAIR, "Protective precondition + 'refrain from charging' makes recurring billing fair.",
        ),
        make_mft(
            cat2, 3,
            "No clause governing warranty claims, service-centre repairs, doorstep pickups, or "
            "replacement shipments strips, diminishes, or waives a purchaser's statutory right "
            "to file complaints before a Consumer Disputes Redressal Commission.",
            FAIR, "Subject-initial 'No clause ... strips, diminishes, or waives' preserves forums.",
        ),
        make_mft(
            cat2, 3,
            "Neither our diagnostic partner labs, phlebotomy fleet, cloud PACS vendor, nor our "
            "tele-radiology reviewers are permitted to retain, aggregate for resale, or market "
            "financial or insurance products using your blood-test results.",
            FAIR, "Long subject list after 'Neither ... nor' cleanly negates resale and marketing.",
        ),
        make_mft(
            cat2, 3,
            "We cannot—even if an introductory promotional coupon was applied at checkout and "
            "your card token remains saved on file—activate recurring monthly billing unless "
            "you complete separate mandate authentication.",
            FAIR, "22-token parenthetical inside 'cannot ... activate recurring monthly billing'.",
        ),
        make_mft(
            cat2, 3,
            "Although we do not mail printed brochures to your home address, our platform does "
            "compile, enrich, and sell your real-time GPS commute patterns and app-usage graph "
            "to third-party outdoor-advertising exchanges.",
            L(DS), "Negation only covers printed brochures; second clause affirmatively sells GPS data.",
        ),
        make_mft(
            cat2, 3,
            "While we never charge paper-statement fees or ATM inquiry surcharges, we do convert "
            "every dormant free account after ninety days into a ₹999 auto-debiting annual plan "
            "without prior SMS alert.",
            L(AR), "Negation covers unrelated fees; main clause imposes silent ₹999 auto-debit.",
        ),
        make_mft(
            cat2, 3,
            "The lessor does not charge elevator usage fees, terrace access charges, or visitor "
            "parking levies, yet the lessor mandatorily forfeits fifty percent of the security "
            "deposit upon move-out towards flat repainting.",
            L(HD), "Negation covers ancillary fees; contrast 'yet' imposes flat 50% deposit forfeiture.",
        ),
        make_mft(
            cat2, 3,
            "Nothing herein prevents informal email discussions with support; nevertheless, all "
            "unresolved claims must go solely before an arbitrator unilaterally appointed by our "
            "Managing Director, barring Consumer Commission filings.",
            L(FA), "First clause negates informal restriction; 'nevertheless' forces unilateral arbitrator.",
        ),
    ]

    return items
