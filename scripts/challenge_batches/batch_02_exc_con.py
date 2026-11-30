"""Batch 2: exception_flip (46) and consent_mechanics (46)."""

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
    # Category 3: exception_flip — 46 items (16 DIR pairs, 2 INVx3, 8 MFT)
    # =========================================================================
    cat3 = "exception_flip"

    items += make_dir_pair(
        cat3, "exc_01", 3,
        "We never sell or rent your personal contact records to external entities, except to "
        "chartered commercial sponsors who subsidise your free account tier.",
        L(DS), "Opening negation flipped by 'except to chartered commercial sponsors'.",
        "We never sell or rent your personal contact records to external entities, except when "
        "compelled by a binding warrant or statutory order of an Indian court.",
        FAIR, "Narrow carve-out strictly for mandatory court orders is fair.",
    )
    items += make_dir_pair(
        cat3, "exc_02", 3,
        "Security deposits are 100% refundable within ten days of vacating, save that one full "
        "month's rent is mandatorily retained towards standard interior repainting.",
        L(HD), "'save that' carve-out imposes a flat 1-month repainting deduction regardless of condition.",
        "Security deposits are 100% refundable within ten days of vacating, save for unpaid "
        "electricity bills and documented repair costs exceeding fair wear and tear.",
        FAIR, "Carve-out limited strictly to unpaid utilities and documented damage is fair.",
    )
    items += make_dir_pair(
        cat3, "exc_03", 3,
        "Free trials never auto-convert into paid plans, unless the user leaves a saved UPI ID "
        "on file, in which case ₹1,999 is debited silently at midnight on Day 7.",
        L(AR), "'unless' flip silently auto-debits ₹1,999 whenever a UPI ID is on file.",
        "Free trials never auto-convert into paid plans, unless on or after Day 7 the user "
        "explicitly selects a paid plan and completes fresh AFA authentication.",
        FAIR, "Requiring explicit post-trial selection and fresh authentication is fair.",
    )
    items += make_dir_pair(
        cat3, "exc_04", 3,
        "Arbitration shall be conducted by a mutually agreed neutral practitioner, provided "
        "however that for claims under ₹10 lakh the Company's Legal Head shall be sole appointing "
        "authority.",
        L(FA), "'provided however' hands unilateral appointment to Company's Legal Head for retail claims.",
        "Arbitration shall be conducted by a mutually agreed neutral practitioner, provided "
        "however that failing agreement within 30 days the High Court shall appoint under Sec. 11.",
        FAIR, "Fallback to statutory High Court appointment under Section 11 is fair.",
    )
    items += make_dir_pair(
        cat3, "exc_05", 3,
        "Your health questionnaire is never disclosed outside our clinical team, other than to "
        "nutraceutical marketers and health-loan brokers affiliated with our parent group.",
        L(DS), "'other than' exception discloses sensitive health inputs to marketers and loan brokers.",
        "Your health questionnaire is never disclosed outside our clinical team, other than to "
        "the NABL-accredited lab processing your blood sample under confidentiality terms.",
        FAIR, "Sharing solely with the accredited diagnostic lab processing the user's sample.",
    )
    items += make_dir_pair(
        cat3, "exc_06", 2,
        "You may cancel your annual cloud-notebook plan online at any time, except during the "
        "final forty-five days preceding renewal when only notarised postal notice is accepted.",
        L(AR), "Blocking online cancellation during the 45 days before renewal traps subscribers.",
        "You may cancel your annual cloud-notebook plan online at any time, except that already "
        "completed past billing months are not retroactively refunded.",
        FAIR, "Online cancellation remains unrestricted; non-refund of past consumed months is fair.",
    )
    items += make_dir_pair(
        cat3, "exc_07", 3,
        "No caution money shall be forfeited upon hostel withdrawal, barring withdrawals within "
        "the first nine months where 100% of the ₹50,000 caution deposit stands confiscated.",
        L(HD), "'barring' exception confiscates 100% of a ₹50,000 caution deposit during 9 months.",
        "No caution money shall be forfeited upon hostel withdrawal, barring verified breakage "
        "of laboratory glassware documented in a signed inventory sheet.",
        FAIR, "Deduction strictly for verified, signed breakage of equipment is fair.",
    )
    items += make_dir_pair(
        cat3, "exc_08", 3,
        "Nothing in these Terms limits your statutory legal remedies, except that you waive "
        "all filings before Consumer Commissions in favour of company-nominated arbitration.",
        L(FA), "'except that' explicitly waives Consumer Commissions and imposes company arbitration.",
        "Nothing in these Terms limits your statutory legal remedies, including your right to "
        "approach the District Consumer Commission or the RBI Ombudsman.",
        FAIR, "Explicitly preserving Consumer Commission and Ombudsman access is fair.",
    )
    items += make_dir_pair(
        cat3, "exc_09", 3,
        "We do not share location trails with external companies, subject to our right to "
        "license precision footfall feeds to retail-mall advertising syndicates.",
        L(DS), "'subject to our right to license' overrides the initial no-sharing assurance.",
        "We do not share location trails with external companies, subject only to emergency "
        "SOS dispatch to ambulance responders when you press the panic button.",
        FAIR, "User-triggered SOS ambulance location dispatch is fair and protective.",
    )
    items += make_dir_pair(
        cat3, "exc_10", 2,
        "Recurring debit amounts remain fixed across your membership, save where we revise "
        "catalogue pricing and charge the higher tariff automatically without pre-debit notice.",
        L(AR), "'save where' permits unilateral price hikes billed automatically without notice.",
        "Recurring debit amounts remain fixed across your membership, save where statutory GST "
        "rates change and we notify you at least 30 days ahead with a one-click cancel option.",
        FAIR, "Statutory tax adjustment with 30-day advance notice and 1-click cancel is fair.",
    )
    items += make_dir_pair(
        cat3, "exc_11", 3,
        "Routine wear and tear is never charged to the tenant, with the sole exception of a "
        "mandatory ₹18,000 deep-cleaning and wall-putty deduction from every deposit.",
        L(HD), "'with the sole exception' reintroduces a mandatory flat ₹18,000 deposit deduction.",
        "Routine wear and tear is never charged to the tenant, with deductions restricted "
        "solely to structural damage caused by tenant negligence supported by contractor bills.",
        FAIR, "Restricting deductions to negligence-caused structural damage with bills is fair.",
    )
    items += make_dir_pair(
        cat3, "exc_12", 3,
        "Disputes shall go before an independent arbitral centre, unless the Company elects "
        "within fifteen days to substitute a sole arbitrator from its internal executive roster.",
        L(FA), "'unless the Company elects' grants unilateral substitution from an internal roster.",
        "Disputes shall go before an independent arbitral centre, unless both parties jointly "
        "agree in writing to resolve the claim through court-annexed mediation.",
        FAIR, "Joint written election of court-annexed mediation is symmetric and fair.",
    )
    items += make_dir_pair(
        cat3, "exc_13", 3,
        "Contact lists synced for friend discovery are never monetised, apart from batch "
        "lead-scoring transfers to telecom and credit-card promotional partners.",
        L(DS), "'apart from' authorises commercial lead-scoring transfers of synced contacts.",
        "Contact lists synced for friend discovery are never monetised, and unmatched hashes "
        "are purged from volatile memory within sixty seconds.",
        FAIR, "Immediate purge of unmatched hashes with zero monetisation is fair.",
    )
    items += make_dir_pair(
        cat3, "exc_14", 3,
        "We send a 24-hour pre-debit reminder before every subscription charge, except on "
        "annual plans above ₹2,999 which auto-debit silently seven days ahead of expiry.",
        L(AR), "Carving out annual plans above ₹2,999 for silent early auto-debit is a trap.",
        "We send a 24-hour pre-debit reminder before every subscription charge, and annual "
        "plans above ₹2,999 additionally receive a 7-day email reminder with a cancel button.",
        FAIR, "Additional 7-day reminder on top of the 24-hour pre-debit alert is fair.",
    )
    items += make_dir_pair(
        cat3, "exc_15", 3,
        "Booking token deposits are fully refunded if loan sanction is declined, except an "
        "automatic 40% forfeiture retained as developer forfeiture margin regardless of cost.",
        L(HD), "Retaining 40% of a refundable booking deposit upon loan rejection without loss proof.",
        "Booking token deposits are fully refunded within seven working days if bank home-loan "
        "sanction is declined upon submitting the bank's rejection letter.",
        FAIR, "Full refund within 7 working days upon bank loan rejection is fair.",
    )
    items += make_dir_pair(
        cat3, "exc_16", 3,
        "Tenants retain all statutory protections under state rent law, notwithstanding which "
        "any deposit dispute is barred from the Rent Authority and decided by Landlord's nominee.",
        L(FA), "'notwithstanding which' ousts the Rent Authority in favour of Landlord's nominee.",
        "Tenants retain all statutory protections under state rent law, including full access "
        "to the Rent Authority and Rent Court for deposit disputes.",
        FAIR, "Preserving statutory Rent Authority and Rent Court access is fair.",
    )

    items += make_inv_group(
        cat3, "exc_g1", 3, L(DS),
        "All three variants negate data selling upfront and flip polarity via an affiliate carve-out.",
        [
            "We never trade subscriber profiles for cash, save that we furnish phone numbers and "
            "salary bands to partner NBFCs whose referral commissions fund our free credit tracker.",
            "Subscriber profiles are never sold for direct cash, provided however that partner "
            "NBFCs funding our free credit tracker via referral commissions receive your phone "
            "number and salary band.",
            "Although we do not sell subscriber profiles on open exchanges, we disclose phone "
            "numbers and salary bands to commission-paying partner NBFCs that subsidise our tool.",
        ],
    )
    items += make_inv_group(
        cat3, "exc_g2", 3, L(HD),
        "All three variants promise refundable deposits before carving out a flat deduction.",
        [
            "Your ₹80,000 flat deposit is refundable upon handover, except for a compulsory "
            "₹20,000 deduction towards standard distemper painting and pest treatment.",
            "Save for a mandatory ₹20,000 retention for standard distemper painting and pest "
            "treatment, your ₹80,000 flat deposit is refundable upon handover.",
            "Upon handover we refund your ₹80,000 flat deposit in full, less an automatic non-"
            "negotiable ₹20,000 levy for routine distemper painting and pest treatment.",
        ],
    )

    items += [
        make_mft(
            cat3, 3,
            "No personal data is shared with outside marketers, unless you remain on our free "
            "ad-supported plan where behavioral profiles are auctioned to real-time ad bidders.",
            L(DS), "Exception makes ad-auction data sharing mandatory for all free-plan users.",
        ),
        make_mft(
            cat3, 3,
            "Mandate cancellation is instant via your dashboard, except during the first six "
            "billing cycles when auto-debit revocation is technically disabled.",
            L(AR), "Disabling mandate cancellation for six billing cycles traps recurring users.",
        ),
        make_mft(
            cat3, 3,
            "Arbitrators must satisfy Seventh Schedule neutrality norms, save that the Founder "
            "of the Company may appoint any former consultant of the Company as sole arbitrator.",
            L(FA), "Carve-out lets Founder appoint a former company consultant unilaterally.",
        ),
        make_mft(
            cat3, 3,
            "Equipment security deposits carry zero deductions on return, other than a mandatory "
            "non-refundable 35% calibration and restocking forfeiture on every returned router.",
            L(HD), "35% automatic forfeiture on every intact router deposit is a hidden non-refundable trap.",
        ),
        make_mft(
            cat3, 3,
            "We never debit renewal fees silently, except when a promotional voucher expires, "
            "whereupon annual rack rates are charged via e-NACH without prior notification.",
            L(AR), "Exception triggers silent e-NACH debit at rack rates upon voucher expiry.",
        ),
        make_mft(
            cat3, 2,
            "We never disclose encrypted diary entries to third parties, except where our cloud "
            "backup vendor stores ciphertext blocks without access to your decryption key.",
            FAIR, "Zero-knowledge ciphertext storage by a bound backup processor is fair.",
        ),
        make_mft(
            cat3, 2,
            "Your refundable gas-cylinder deposit is returned in full upon connection surrender, "
            "except if the steel cylinder itself is never returned to the distributor.",
            FAIR, "Withholding equipment deposit only when the physical equipment is not returned is fair.",
        ),
        make_mft(
            cat3, 3,
            "Subscription auto-pay stops immediately upon clicking Cancel, except that any debit "
            "already settled before you clicked Cancel remains governed by the current cycle.",
            FAIR, "Prospective cancellation stopping all future debits immediately is fair.",
        ),
    ]

    # =========================================================================
    # Category 4: consent_mechanics — 46 items (14 DIR pairs, 3 INVx3, 9 MFT)
    # =========================================================================
    cat4 = "consent_mechanics"

    items += make_dir_pair(
        cat4, "con_01", 2,
        "The checkbox authorising us to share your income proofs and mobile number with third-"
        "party loan aggregators is pre-selected at sign-up; unchecking it disables login.",
        L(DS), "Pre-ticked AND service-conditional bundling of third-party lead sharing.",
        "The checkbox authorising us to share your income proofs and mobile number with third-"
        "party loan aggregators is unticked by default, and leaving it blank never affects login.",
        FAIR, "Unticked, unbundled optional opt-in complies with DPDP Section 6 fairness.",
    )
    items += make_dir_pair(
        cat4, "con_02", 3,
        "Continued browsing of product catalogues past thirty seconds constitutes your binding, "
        "irrevocable consent to syndicate your device graph to external ad-broker networks.",
        L(DS), "Deemed consent by passive browsing + irrevocability for external ad-broker sharing.",
        "External partner offers are disabled unless you open Privacy Settings, review named "
        "partners, and toggle on partner sharing, which you may revoke with one tap anytime.",
        FAIR, "Affirmative granular opt-in with instant one-tap withdrawal is fair.",
    )
    items += make_dir_pair(
        cat4, "con_03", 2,
        "Accepting delivery of your SIM card automatically enrols your linked bank account into "
        "an auto-renewing ₹599 entertainment bundle without separate AutoPay mandate consent.",
        L(AR), "Bundling core SIM delivery with automatic recurring add-on enrolment without consent.",
        "Accepting delivery of your SIM card activates voice and data only; optional ₹599 "
        "entertainment bundles require separate opt-in and UPI AutoPay PIN authentication.",
        FAIR, "Unbundled optional add-on requiring separate explicit mandate authentication.",
    )
    items += make_dir_pair(
        cat4, "con_04", 3,
        "To download your paid diagnostic blood report, you must first accept our unified "
        "consent screen permitting telemarketing transfers to partner insurers and pharmacies.",
        L(DS), "Withholding paid clinical report unless user consents to third-party marketing.",
        "Your paid diagnostic blood report downloads immediately; an optional, separate prompt "
        "asks whether you wish to share results with a doctor of your choice.",
        FAIR, "Core service delivered unconditionally; doctor sharing is separate and optional.",
    )
    items += make_dir_pair(
        cat4, "con_05", 2,
        "We share subscriber reading lists with partner book-club marketers on an opt-out basis; "
        "to opt out, post a physical letter with a self-attested ID copy to our Pune office.",
        L(DS), "Opt-out-only third-party marketing sharing compounded by burdensome ID/postal hurdle.",
        "We never share subscriber reading lists with partner book-club marketers unless you "
        "explicitly opt in online, and you can withdraw consent in one click without ID uploads.",
        FAIR, "Opt-in-only sharing with frictionless one-click withdrawal is fair.",
    )
    items += make_dir_pair(
        cat4, "con_06", 3,
        "Checking 'I Agree to Terms' at ticket checkout simultaneously authorises recurring "
        "₹299 monthly VIP club debits starting next month unless cancelled by phone queue.",
        L(AR), "Sneaking recurring VIP subscription consent inside single ticket checkout terms.",
        "Ticket checkout charges only the single journey fare displayed; joining the ₹299 "
        "monthly VIP club requires clicking a separate opt-in card and confirming 24h alerts.",
        FAIR, "Single-purchase checkout kept separate from optional subscription enrolment.",
    )
    items += make_dir_pair(
        cat4, "con_07", 3,
        "Withdrawing consent to third-party ad-partner profiling immediately terminates your "
        "paid annual accounting software licence without refund.",
        L(DS), "Penalising withdrawal of marketing/ad-profiling consent by terminating paid core tool.",
        "Withdrawing consent to optional partner newsletters never restricts or degrades your "
        "paid annual accounting software licence.",
        FAIR, "Zero penalty or service degradation upon withdrawing marketing consent.",
    )
    items += make_dir_pair(
        cat4, "con_08", 2,
        "During webinar sign-up, the toggle 'Share my contact details with 40+ edtech & credit "
        "sponsors' defaults to ON and is tucked inside collapsed 'Advanced Preferences'.",
        L(DS), "Hidden pre-enabled third-party sponsor sharing inside collapsed UI defaults.",
        "During webinar sign-up, sponsor contact-sharing is prominently displayed, defaults to "
        "OFF, and webinar entry works identically when left OFF.",
        FAIR, "Prominent default-OFF toggle with full webinar access when declined.",
    )
    items += make_dir_pair(
        cat4, "con_09", 3,
        "Silence for forty-eight hours after receiving our promotional email converts your "
        "one-time course purchase into an auto-debiting quarterly mentorship subscription.",
        L(AR), "Negative-option / inertia billing converting silence into a recurring subscription.",
        "Promotional emails inviting you to join quarterly mentorship expire automatically if "
        "ignored and never trigger billing without checkout confirmation and AFA.",
        FAIR, "Ignoring promotional invitations triggers zero recurring obligation.",
    )
    items += make_dir_pair(
        cat4, "con_10", 3,
        "Submitting KYC documents for wallet activation grants perpetual, non-revocable "
        "permission to monetise your demographic attributes across group lending marketplaces.",
        L(DS), "Bundling mandatory statutory KYC with perpetual commercial lending-lead monetisation.",
        "KYC documents submitted for wallet activation are used strictly for RBI identity "
        "verification and cannot be repurposed for lending-marketplace marketing.",
        FAIR, "Strict purpose limitation of KYC records to regulatory verification.",
    )
    items += make_dir_pair(
        cat4, "con_11", 2,
        "Redeeming a free warranty extension automatically activates an annual ₹1,199 appliance-"
        "care NACH mandate that renews silently unless cancelled in person at a service hub.",
        L(AR), "Tying free warranty registration to silent annual NACH renewal + in-person cancel.",
        "Redeeming a free warranty extension registers your serial number only and sets up "
        "zero recurring NACH or card mandates.",
        FAIR, "Warranty registration free of hidden recurring mandates.",
    )
    items += make_dir_pair(
        cat4, "con_12", 3,
        "Users who decline cross-app behavioural ad brokering are charged a ₹499 monthly "
        "'privacy administration surcharge' debited automatically.",
        L(DS), "Coercive surcharge penalising users who refuse third-party ad brokering.",
        "Users who decline optional partner marketing pay the exact same subscription price "
        "and receive identical product functionality.",
        FAIR, "Price and feature parity when declining optional third-party marketing.",
    )
    items += make_dir_pair(
        cat4, "con_13", 3,
        "Opening the parcel seal constitutes deemed assent to unilateral arbitration by our "
        "Legal Director and full waiver of Consumer Commission remedies.",
        L(FA), "Shrink-wrap deemed consent used to impose unilateral arbitrator + forum waiver.",
        "Dispute resolution remains governed by statutory consumer forums; optional neutral "
        "mediation requires mutual written election after a dispute arises.",
        FAIR, "Post-dispute mutual election preserving statutory consumer forums is fair.",
    )
    items += make_dir_pair(
        cat4, "con_14", 3,
        "Clicking 'View Flat Photos' binds prospective tenants to forfeit 100% of their ₹25,000 "
        "visit token deposit even if the landlord cancels the lease before signing.",
        L(HD), "Deemed UI click forfeiting 100% of a token deposit even upon landlord cancellation.",
        "Any ₹25,000 token advance is held in escrow and refunded 100% within 48 hours if "
        "either party declines to execute the lease.",
        FAIR, "Full 48-hour escrow refund when lease is not executed is fair.",
    )

    items += make_inv_group(
        cat4, "con_g1", 3, L(DS),
        "All three variants bundle core utility access with mandatory third-party marketing consent.",
        [
            "Access to invoice PDF exports is contingent upon granting blanket permission for "
            "our commercial partners to contact you with business-loan and insurance pitches.",
            "You cannot export invoice PDFs unless you enable blanket consent allowing external "
            "commercial partners to pitch insurance and business loans to your registered number.",
            "Blanket authorisation for external insurance and business-loan partners to market "
            "to you is mandatory to unlock invoice PDF exports.",
        ],
    )
    items += make_inv_group(
        cat4, "con_g2", 3, FAIR,
        "All three variants describe DPDP-aligned unbundled, revocable opt-in consent.",
        [
            "Partner scholarship alerts require an explicit, unticked opt-in separate from exam "
            "registration, and revoking that consent in Settings takes effect immediately.",
            "Exam registration works without opting into partner scholarship alerts; the opt-in "
            "box starts unchecked and can be switched off instantaneously in Settings.",
            "We keep partner scholarship alerts unchecked and separate from exam sign-up so "
            "students may decline or withdraw consent anytime without affecting exam entry.",
        ],
    )
    items += make_inv_group(
        cat4, "con_g3", 3, L(AR),
        "All three variants use pre-checked / negative-option enrolment for recurring charges.",
        [
            "At grocery checkout, a pre-ticked box enrols you into a ₹399 monthly membership "
            "that bills your saved UPI mandate without pre-debit reminders.",
            "Unless you manually untick the pre-selected membership box at grocery checkout, "
            "₹399 is billed monthly via your saved UPI mandate with no pre-debit alert.",
            "A default-checked checkout box adds a recurring ₹399 monthly plan to your saved "
            "UPI mandate and waives advance pre-debit notifications.",
        ],
    )

    items += [
        make_mft(
            cat4, 3,
            "By connecting your Gmail inbox to track flight tickets, you grant an irrevocable "
            "right to sell extracted e-commerce receipt histories to hedge-fund research desks.",
            L(DS), "Bundling travel utility permission with selling inbox receipt data to hedge funds.",
        ),
        make_mft(
            cat4, 3,
            "Consent to share your child's mock-test percentiles with partner coaching franchises "
            "cannot be withdrawn once a free diagnostic test has been attempted.",
            L(DS), "Barring consent withdrawal for sharing student data with commercial franchises.",
        ),
        make_mft(
            cat4, 2,
            "Our Consent Manager dashboard lets you view every active data permission, decline "
            "all marketing categories in one tap, and trigger Section 12 erasure upon closure.",
            FAIR, "DPDP Consent Manager transparency, one-tap decline, and erasure support.",
        ),
        make_mft(
            cat4, 2,
            "Enabling biometric fingerprint login stores your template solely inside your phone's "
            "hardware Secure Enclave and is completely optional; PIN login remains available.",
            FAIR, "Optional local hardware enclave authentication with PIN alternative is fair.",
        ),
        make_mft(
            cat4, 3,
            "Accepting a free textbook sample automatically commits your saved card to twelve "
            "monthly ₹799 study-guide shipments that cannot be cancelled online.",
            L(AR), "Negative-option continuity subscription bundled into a free sample claim.",
        ),
        make_mft(
            cat4, 2,
            "Push notifications for order dispatch and OTP verification are transactional; "
            "promotional partner messages require a separate opt-in toggle in Notification Hub.",
            FAIR, "Clean separation of transactional alerts from opt-in partner promotions.",
        ),
        make_mft(
            cat4, 3,
            "Users must upload a notarised affidavit and wait sixty business days to withdraw "
            "previously pre-ticked consent for third-party telemarketing transfers.",
            L(DS), "Pre-ticked consent paired with punitive notarised-affidavit withdrawal barrier.",
        ),
        make_mft(
            cat4, 2,
            "Before any recurring SIP mandate is registered, you review the exact cap, frequency, "
            "and end date on your bank's AFA screen and can pause or revoke online anytime.",
            FAIR, "Transparent AFA registration with full online pause/revoke control is fair.",
        ),
        make_mft(
            cat4, 3,
            "Declining optional cookies never blocks article access, and analytical telemetry "
            "is collected only after affirmative opt-in without third-party ad-exchange syncing.",
            FAIR, "Unconditional access on cookie decline and zero ad-exchange syncing.",
        ),
    ]

    return items
