"""Batch 3: definition_indirection (44) and numeric_thresholds (48)."""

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
    # Category 5: definition_indirection — 44 items (12 DIR pairs, 3 INVx3, 11 MFT)
    # =========================================================================
    cat5 = "definition_indirection"

    items += make_dir_pair(
        cat5, "def_01", 3,
        "'Ecosystem Collaborators' means independent data brokers, ad exchanges, and lead "
        "buyers. You authorise us to transmit Customer Profile Attributes to Ecosystem "
        "Collaborators upon registration.",
        L(DS), "Defined term 'Ecosystem Collaborators' smuggles data brokers into routine sharing.",
        "'Ecosystem Collaborators' means contracted cloud-hosting and payment-settlement "
        "processors bound by strict confidentiality. You authorise us to transmit encrypted "
        "tokens to Ecosystem Collaborators solely to process orders.",
        FAIR, "Defined term strictly bounded to confidential cloud and payment processors.",
    )
    items += make_dir_pair(
        cat5, "def_02", 3,
        "'Standard Exit Adjustment' means a mandatory, non-refundable deduction equal to forty "
        "days' licence fee regardless of room condition. Upon vacating, the Caution Sum is "
        "returned net of the Standard Exit Adjustment.",
        L(HD), "Defined 'Standard Exit Adjustment' hides a mandatory 40-day flat deposit deduction.",
        "'Standard Exit Adjustment' means verified arrears of metered electricity and documented "
        "breakage beyond fair wear and tear. Upon vacating, the Caution Sum is returned net of "
        "the Standard Exit Adjustment.",
        FAIR, "Defined term restricts deductions to metered arrears and documented breakage.",
    )
    items += make_dir_pair(
        cat5, "def_03", 3,
        "'Designated Adjudicator' refers to the Senior Vice-President (Legal) of the Company "
        "or her unilateral appointee. Every Subscriber Claim shall be finally decided by the "
        "Designated Adjudicator to the exclusion of Consumer Commissions.",
        L(FA), "Defined 'Designated Adjudicator' conceals unilateral officer appointment + waiver.",
        "'Designated Adjudicator' refers to an independent arbitrator appointed by the Mumbai "
        "Centre for International Arbitration. Either party may refer unresolved claims to the "
        "Designated Adjudicator without prejudice to Consumer Commission remedies.",
        FAIR, "Defined term points to independent institutional appointment preserving forums.",
    )
    items += make_dir_pair(
        cat5, "def_04", 3,
        "'Continuity Protocol' means automatic annual charging of your saved UPI AutoPay at "
        "revised list rates with pre-debit reminders waived and cancellation restricted to "
        "physical post. All Introductory Passes enrol in the Continuity Protocol.",
        L(AR), "Defined 'Continuity Protocol' embeds silent rate hikes, waived alerts, postal cancel.",
        "'Continuity Protocol' means optional monthly renewal preceded by a 36-hour SMS alert "
        "containing a one-click cancel link. Introductory Passes join the Continuity Protocol "
        "only if you opt in after trial expiry.",
        FAIR, "Defined protocol provides opt-in post-trial entry, 36h alert, and 1-click cancel.",
    )
    items += make_dir_pair(
        cat5, "def_05", 3,
        "'Permitted Monetisation Uses' encompasses licensing hashed phone numbers and salary "
        "slips to third-party credit-card marketers. Core Account Data may be processed for "
        "all Permitted Monetisation Uses as a condition of service.",
        L(DS), "Indirection via 'Permitted Monetisation Uses' bundles salary/phone brokering.",
        "'Permitted Service Uses' encompasses generating your downloadable payslip archive and "
        "statutory PF summaries on encrypted servers. Core Account Data is processed solely "
        "for Permitted Service Uses.",
        FAIR, "Defined 'Permitted Service Uses' is strictly limited to user-requested payroll tools.",
    )
    items += make_dir_pair(
        cat5, "def_06", 3,
        "'Minimum Retention Component' equals ₹30,000 of the ₹75,000 tenant security deposit, "
        "deemed permanently earned by the Lessor upon key handover. Only the surplus above the "
        "Minimum Retention Component is refundable at lease end.",
        L(HD), "Defined 'Minimum Retention Component' turns ₹30,000 of security deposit non-refundable.",
        "'Minimum Retention Component' equals ₹0 whenever utility bills are cleared and fixtures "
        "show only ordinary wear. The entire ₹75,000 security deposit is refunded within seven "
        "days of lease end.",
        FAIR, "Zero retention on normal handover with 7-day full refund is fair.",
    )
    items += make_dir_pair(
        cat5, "def_07", 3,
        "'Valid Termination Notice' means a hand-delivered letter stamped at our registered "
        "headquarters at least 45 days before billing. Online subscriptions renew automatically "
        "unless a Valid Termination Notice is received.",
        L(AR), "Defined 'Valid Termination Notice' requires in-person head-office delivery 45d ahead.",
        "'Valid Termination Notice' means clicking 'Cancel Plan' in Account Settings at any "
        "moment prior to midnight before your renewal date. Online subscriptions stop renewing "
        "immediately upon a Valid Termination Notice.",
        FAIR, "Defined notice is instant online self-serve cancellation up to renewal eve.",
    )
    items += make_dir_pair(
        cat5, "def_08", 3,
        "'Empanelled Roster' means three former retainers selected solely by the Financier's "
        "Board. Borrowers must nominate their sole arbitrator exclusively from the Empanelled "
        "Roster.",
        L(FA), "Defined 'Empanelled Roster' forces selection from a closed lender-curated panel.",
        "'Empanelled Roster' means the public panel of neutral arbitrators maintained by the "
        "High Court Arbitration Centre. Parties may mutually select an arbitrator from the "
        "Empanelled Roster.",
        FAIR, "Court-maintained neutral public roster with mutual selection is fair.",
    )
    items += make_dir_pair(
        cat5, "def_09", 3,
        "'Sponsor Consideration' includes per-lead referral fees paid by external wealth "
        "managers receiving your tax return summary. We may disclose Uploaded Filings to "
        "generate Sponsor Consideration.",
        L(DS), "Defined 'Sponsor Consideration' authorises selling tax summaries for lead fees.",
        "'Sponsor Consideration' is strictly prohibited on our tax portal; Uploaded Filings "
        "are never disclosed to external wealth managers or lead buyers.",
        FAIR, "Explicitly banning Sponsor Consideration and external disclosure is fair.",
    )
    items += make_dir_pair(
        cat5, "def_10", 3,
        "'Lock-In Default Event' occurs if a co-living resident relocates before Month 11 for "
        "job transfer or illness. Upon any Lock-In Default Event, the entire three-month "
        "Refundable Deposit stands forfeited.",
        L(HD), "Indirection via 'Lock-In Default Event' triggers 100% 3-month deposit confiscation.",
        "'Lock-In Exit Adjustment' applies only if a resident leaves without serving 30 days' "
        "notice, deducting solely the unserved notice days while refunding the rest of the "
        "deposit.",
        FAIR, "Proportionate unserved notice-period adjustment refunding remaining deposit is fair.",
    )
    items += make_dir_pair(
        cat5, "def_11", 3,
        "'Evergreen Rollover' denotes automatic conversion of a 3-day ₹9 trial into an ₹8,999 "
        "annual debit without pre-debit SMS alerts. Activating any trial enables Evergreen "
        "Rollover.",
        L(AR), "Defined 'Evergreen Rollover' hides silent ₹9-to-₹8,999 conversion without alert.",
        "'Trial Sunset' denotes automatic pause of access when your 3-day ₹9 preview ends, "
        "with zero recurring debits unless you later purchase an annual pass.",
        FAIR, "Automatic pause at trial end without recurring charge is fair.",
    )
    items += make_dir_pair(
        cat5, "def_12", 3,
        "'Excluded Forums' comprises all District, State, and National Consumer Commissions "
        "and Rent Authorities. Customers covenant never to institute proceedings before any "
        "Excluded Forums.",
        L(FA), "Defined 'Excluded Forums' ousts statutory Consumer Commissions and Rent Authorities.",
        "'Preserved Forums' comprises all District, State, and National Consumer Commissions "
        "and Rent Authorities, which remain fully open to customers at all times.",
        FAIR, "Defined 'Preserved Forums' explicitly safeguards statutory access.",
    )

    items += make_inv_group(
        cat5, "def_g1", 3, L(DS),
        "All three passages define a benign-sounding term to include commercial ad/lead brokers.",
        [
            "In this Policy, 'Service Enablers' includes third-party programmatic ad exchanges "
            "and lead aggregators. We transmit your verified mobile number and cart history to "
            "Service Enablers.",
            "'Service Enablers' is defined herein to cover external lead aggregators and "
            "programmatic ad exchanges; upon checkout, your cart history and verified mobile "
            "number are shared with Service Enablers.",
            "We share your verified mobile number and cart history with 'Service Enablers', a "
            "term defined in Clause 1.4 to include programmatic ad exchanges and lead aggregators.",
        ],
    )
    items += make_inv_group(
        cat5, "def_g2", 3, L(FA),
        "All three passages define 'Neutral Authority' as an officer controlled by the company.",
        [
            "'Neutral Authority' means an adjudicator appointed solely by the Company's General "
            "Counsel. Any billing dispute must be submitted exclusively to the Neutral Authority.",
            "All billing disputes are decided exclusively by the 'Neutral Authority', defined "
            "as a sole arbitrator nominated unilaterally by the Company's General Counsel.",
            "Under Section 9, 'Neutral Authority' denotes the Company General Counsel's sole "
            "nominee, before whom all billing disputes must be exclusively arbitrated.",
        ],
    )
    items += make_inv_group(
        cat5, "def_g3", 3, L(HD),
        "All three passages use 'Restoration Reserve' to disguise a mandatory non-refundable cut.",
        [
            "'Restoration Reserve' means thirty-five percent of the tenant's security deposit, "
            "retained automatically at lease expiry irrespective of flat condition.",
            "Thirty-five percent of the tenant's security deposit constitutes the 'Restoration "
            "Reserve', which the landlord retains automatically upon lease expiry regardless of "
            "wear or damage.",
            "At lease expiry, the landlord automatically withholds the 'Restoration Reserve'—defined "
            "as a fixed 35% slice of the security deposit—irrespective of property condition.",
        ],
    )

    items += [
        make_mft(
            cat5, 3,
            "'Commercial Affiliates' includes external insurance telemarketers and credit bureaus "
            "buying marketing lists. Registering an account authorises disclosure of KYC fields "
            "to Commercial Affiliates.",
            L(DS), "Definitional link turns routine KYC disclosure into telemarketing sale.",
        ),
        make_mft(
            cat5, 3,
            "'Dormancy Renewal' means charging ₹2,400 annually via NACH without advance notice "
            "whenever an account is inactive for 60 days. Every free wallet is subject to "
            "Dormancy Renewal.",
            L(AR), "Defined 'Dormancy Renewal' imposes silent annual NACH charges on free accounts.",
        ),
        make_mft(
            cat5, 3,
            "'Deemed Forfeiture Trigger' includes vacating on the scheduled lease end date if "
            "walls are not freshly repainted at tenant cost using landlord's contractor. Any "
            "Deemed Forfeiture Trigger confiscates 100% of the caution deposit.",
            L(HD), "Defined trigger confiscates 100% of deposit unless tenant pays landlord contractor.",
        ),
        make_mft(
            cat5, 3,
            "'Appointing Body' means the Credit Committee of the Lender. The sole arbitrator "
            "hearing any borrower grievance shall be named exclusively by the Appointing Body.",
            L(FA), "Defined 'Appointing Body' vests sole arbitrator selection in Lender's committee.",
        ),
        make_mft(
            cat5, 3,
            "'Channel Parity Rule' means subscribers may cancel recurring plans inside the exact "
            "mobile or web flow used at sign-up. All memberships follow the Channel Parity Rule.",
            FAIR, "Defined 'Channel Parity Rule' guarantees symmetric self-serve cancellation.",
        ),
        make_mft(
            cat5, 3,
            "'Bound Infrastructure Vendors' means encrypted DNS, CDN, and payment-gateway "
            "operators contractually barred from secondary data use. Telemetry is routed solely "
            "to Bound Infrastructure Vendors.",
            FAIR, "Defined term restricts telemetry strictly to contractually bound processors.",
        ),
        make_mft(
            cat5, 3,
            "'Verified Damage Deduction' means repair costs backed by third-party GST invoices "
            "for breakage beyond ordinary wear. Deposits are reduced solely by Verified Damage "
            "Deductions.",
            FAIR, "Defined deduction requires GST-invoiced breakage beyond ordinary wear.",
        ),
        make_mft(
            cat5, 3,
            "'Statutory Carve-Out' refers to complaints before Consumer Commissions, RERA, and "
            "Rent Courts. Nothing in our arbitration clause restricts any Statutory Carve-Out.",
            FAIR, "Defined carve-out preserves all statutory consumer, housing, and rent forums.",
        ),
        make_mft(
            cat5, 3,
            "'Silent Escalation Factor' equals a 25% automatic markup applied to each renewal "
            "cycle debited via saved card without pre-debit intimation. Annual Pro plans carry "
            "the Silent Escalation Factor.",
            L(AR), "Defined markup escalates recurring charges by 25% silently without notice.",
        ),
        make_mft(
            cat5, 3,
            "'Audience Co-Op' means an external consortium of retail advertisers pooling user "
            "identifiers for cross-app targeting. Free-tier profiles are synced daily to the "
            "Audience Co-Op.",
            L(DS), "Defined 'Audience Co-Op' syncs user identifiers to external ad consortium.",
        ),
        make_mft(
            cat5, 3,
            "'Administrative Caution Slice' means ₹12,000 of your ₹40,000 hostel deposit "
            "classified as non-refundable from Day 1. Only the balance above the Administrative "
            "Caution Slice is returnable.",
            L(HD), "Reclassifying ₹12,000 of a hostel deposit as non-refundable from Day 1.",
        ),
    ]

    # =========================================================================
    # Category 6: numeric_thresholds — 48 items (16 DIR pairs, 3 INVx3, 7 MFT)
    # =========================================================================
    cat6 = "numeric_thresholds"

    items += make_dir_pair(
        cat6, "num_01", 3,
        "For recurring UPI AutoPay plans, our gateway dispatches a pre-debit SMS notification "
        "just 1 hour prior to charging your account.",
        L(AR), "1-hour pre-debit notice falls well below the 24-hour RBI E-mandate 2026 floor.",
        "For recurring UPI AutoPay plans, our gateway dispatches a pre-debit SMS notification "
        "at least 24 hours prior to charging your account, complete with a one-tap opt-out link.",
        FAIR, "24-hour advance pre-debit notice with one-tap opt-out meets statutory fairness.",
    )
    items += make_dir_pair(
        cat6, "num_02", 3,
        "Monthly fitness-app subscriptions bought in-app must be cancelled at least 45 calendar "
        "days before the next monthly billing date, failing which another month is charged.",
        L(AR), "Requiring 45 days' notice on a 30-day recurring digital plan locks users in.",
        "Monthly fitness-app subscriptions bought in-app may be cancelled up to 1 minute before "
        "midnight preceding the next monthly billing date with zero penalty.",
        FAIR, "Self-serve cancellation up to renewal eve with zero penalty is fair.",
    )
    items += make_dir_pair(
        cat6, "num_03", 3,
        "After peaceful handover and bill clearance, the landlord may retain the interest-free "
        "security deposit for 180 business days while deciding arbitrary maintenance offsets.",
        L(HD), "180-business-day (~9 month) retention + arbitrary offset discretion is predatory.",
        "After peaceful handover and bill clearance, the landlord shall refund the security "
        "deposit within 15 calendar days via bank transfer.",
        FAIR, "15-day refund post handover and utility clearance is fair.",
    )
    items += make_dir_pair(
        cat6, "num_04", 3,
        "Pre-transaction e-mandate alerts are sent 30 minutes before midnight debit, and "
        "revocation requests submitted less than 14 days ahead are ignored.",
        L(AR), "30-minute alert + ignoring revocations within 14 days violates fair mandate norms.",
        "Pre-transaction e-mandate alerts are sent 48 hours before debit, and revocation "
        "requests take effect immediately up to the scheduled debit window.",
        FAIR, "48-hour advance notice + immediate revocation effectiveness is fair.",
    )
    items += make_dir_pair(
        cat6, "num_05", 2,
        "Even if zero damage occurs during a 6-month stay, 25% of the ₹1,00,000 caution deposit "
        "is automatically deducted as a fixed turnover charge.",
        L(HD), "Automatic 25% (₹25,000) deduction with zero damage is a hidden forfeiture.",
        "Where zero damage occurs beyond ordinary wear during a 6-month stay, 0% of the "
        "₹1,00,000 caution deposit is deducted and the full ₹1,00,000 is refunded.",
        FAIR, "0% deduction and 100% deposit refund when no damage occurs is fair.",
    )
    items += make_dir_pair(
        cat6, "num_06", 3,
        "Recurring card charges of ₹18,500 per quarter execute automatically without per-cycle "
        "Additional Factor of Authentication or 24-hour pre-debit alert.",
        L(AR), "₹18,500 exceeds the ₹15,000 RBI general AFA cap and omits 24h pre-debit notice.",
        "Recurring card charges of ₹18,500 per quarter execute only after 24-hour pre-debit "
        "intimation and per-cycle Additional Factor of Authentication by the cardholder.",
        FAIR, "Complies with both 24-hour pre-debit notice and >₹15,000 per-cycle AFA.",
    )
    items += make_dir_pair(
        cat6, "num_07", 2,
        "Trial users have a 15-minute window on Day 7 between 02:00 AM and 02:15 AM IST to "
        "cancel before annual ₹4,999 billing fires.",
        L(AR), "Restricting trial cancellation to a 15-minute 2 AM window is a classic dark pattern.",
        "Trial users may cancel at any hour across all 7 trial days from Account Settings "
        "before annual ₹4,999 billing fires, preceded by a 24-hour reminder.",
        FAIR, "Unrestricted 24x7 self-serve cancellation across the entire trial + 24h reminder.",
    )
    items += make_dir_pair(
        cat6, "num_08", 3,
        "Borrowers must select an arbitrator from a closed list of 2 individuals handpicked "
        "by the NBFC's Managing Director.",
        L(FA), "A closed 2-person panel handpicked by the NBFC's MD is unilateral control.",
        "Borrowers and the NBFC jointly appoint a neutral sole arbitrator from an independent "
        "arbitral institution's public roster of 250+ accredited practitioners.",
        FAIR, "Joint appointment from a broad independent institutional roster is fair.",
    )
    items += make_dir_pair(
        cat6, "num_09", 3,
        "Vacating 3 days prior to the 11-month lease end date forfeits 100% of the 3-month "
        "security deposit in addition to full 11th-month rent.",
        L(HD), "Forfeiting a 3-month deposit when 11th-month rent is already paid is punitive.",
        "Vacating 3 days prior to the 11-month lease end date once 11th-month rent is paid "
        "incurs ₹0 penalty and preserves 100% of the refundable security deposit.",
        FAIR, "Zero penalty and full deposit refund when rent for the term is paid.",
    )
    items += make_dir_pair(
        cat6, "num_10", 3,
        "Annual SaaS consumer plans auto-renew at up to 40% higher tariff each year without "
        "advance email notice unless cancelled 60 days ahead.",
        L(AR), "Unannounced 40% price escalation + 60-day cancellation cutoff is predatory.",
        "Annual SaaS consumer plans renew at the exact same tariff after a 30-day email "
        "reminder and a 24-hour pre-debit SMS with instant one-click cancellation.",
        FAIR, "Unchanged price + 30-day & 24-hour advance alerts + instant 1-click cancel.",
    )
    items += make_dir_pair(
        cat6, "num_11", 3,
        "Marketing opt-out requests take 120 business days to process, during which we continue "
        "selling your live location and credit-score tier to external lead brokers.",
        L(DS), "Continuing to sell live location & credit tier across a 120-day delay is abusive.",
        "We never sell your location or credit-score tier to lead brokers, and revoking optional "
        "first-party email updates takes effect within 10 seconds.",
        FAIR, "Zero broker selling and near-instant revocation of optional first-party updates.",
    )
    items += make_dir_pair(
        cat6, "num_12", 2,
        "Appliance-rental security deposits suffer a mandatory ₹4,500 deduction per year of "
        "use even when the refrigerator is returned in working order.",
        L(HD), "Charging ₹4,500/year out of a refundable security deposit for ordinary use.",
        "Appliance-rental security deposits are refunded 100% within 5 working days when the "
        "refrigerator is returned in working order with normal wear.",
        FAIR, "100% refund within 5 working days for normal working return is fair.",
    )
    items += make_dir_pair(
        cat6, "num_13", 3,
        "Pre-debit NACH notifications are sent 4 hours prior to debit, without an opt-out link.",
        L(AR), "4-hour notice without opt-out violates the 24-hour + opt-out mandate standard.",
        "Pre-debit NACH notifications are sent 28 hours prior to debit and include a direct "
        "mandate pause and opt-out link.",
        FAIR, "28-hour advance notice (>=24h) with direct pause/opt-out link is fair.",
    )
    items += make_dir_pair(
        cat6, "num_14", 3,
        "Tenants must pay a fixed ₹35,000 painting deduction out of a ₹70,000 deposit even "
        "after a 2-month short-term stay.",
        L(HD), "Mandatory 50% (₹35,000) flat painting cut after a 2-month stay is unconscionable.",
        "Tenants pay ₹0 painting deduction out of a ₹70,000 deposit for ordinary wear after "
        "a 2-month stay, with settlement completed in 7 days.",
        FAIR, "Zero deduction for ordinary wear and 7-day settlement is fair.",
    )
    items += make_dir_pair(
        cat6, "num_15", 3,
        "Online cancellation is disabled; subscribers must call between 14:00 and 14:30 IST "
        "on Tuesdays at least 21 days prior to renewal.",
        L(AR), "30-minute weekly phone window + 21-day cutoff blocks online cancellation.",
        "Online cancellation is open 24 hours a day, 7 days a week inside your profile page "
        "right up to the renewal timestamp.",
        FAIR, "24x7 online self-serve cancellation up to renewal timestamp is fair.",
    )
    items += make_dir_pair(
        cat6, "num_16", 3,
        "To contest a ₹500 wallet discrepancy, the customer must deposit ₹75,000 upfront "
        "towards a company-appointed sole arbitrator and waive Consumer Commission access.",
        L(FA), "Prohibitive ₹75,000 upfront fee + company-appointed arbitrator + forum waiver.",
        "To contest a ₹500 wallet discrepancy, the customer may escalate free of cost to the "
        "RBI Ombudsman or District Consumer Commission.",
        FAIR, "Zero-cost statutory Ombudsman and Consumer Commission escalation is fair.",
    )

    items += make_inv_group(
        cat6, "num_g1", 3, L(AR),
        "All three variants give sub-24h pre-debit notice (2h / 90m / 3h) on recurring debits.",
        [
            "Recurring ₹999 subscription debits trigger an automated alert only 2 hours before "
            "your linked UPI AutoPay account is charged.",
            "Our payment scheduler sends pre-debit intimation 90 minutes ahead of charging your "
            "linked UPI AutoPay for ₹999 recurring renewals.",
            "Linked UPI AutoPay accounts receive just 3 hours' advance notice prior to each "
            "₹999 recurring subscription debit.",
        ],
    )
    items += make_inv_group(
        cat6, "num_g2", 3, FAIR,
        "All three variants satisfy >=24h advance notice (24h / 36h / 48h) + 1-click cancel.",
        [
            "We notify you 24 hours before every ₹499 renewal debit with a one-click cancel "
            "link inside the message.",
            "Thirty-six hours ahead of each ₹499 renewal charge, you receive an SMS and email "
            "carrying a direct one-click cancellation link.",
            "Every ₹499 recurring renewal is preceded 48 hours earlier by a pre-debit alert "
            "with instant one-click opt-out.",
        ],
    )
    items += make_inv_group(
        cat6, "num_g3", 3, L(HD),
        "All three variants hold security deposits >120 days interest-free with flat deductions.",
        [
            "Landlord retains the security deposit interest-free for 150 days post handover and "
            "deducts a mandatory ₹15,000 polishing fee.",
            "Following key return, the security deposit is held for 135 days without interest "
            "and reduced by a flat ₹15,000 floor-polishing deduction.",
            "A flat ₹15,000 polishing charge is deducted from the security deposit, with the "
            "remainder refunded 160 days after vacant possession.",
        ],
    )

    items += [
        make_mft(
            cat6, 3,
            "Quarterly coaching-app renewals of ₹16,999 are charged via standing card mandate "
            "with 6 hours' SMS notice and zero per-transaction OTP.",
            L(AR), "Exceeds ₹15,000 per-cycle AFA threshold AND gives only 6-hour notice (<24h).",
        ),
        make_mft(
            cat6, 3,
            "Cancelling a ₹199/month music plan requires 30 days' prior email notice, ensuring "
            "at least one extra monthly debit after you request cancellation.",
            L(AR), "30-day notice on a monthly plan guarantees an unwanted extra billing cycle.",
        ),
        make_mft(
            cat6, 3,
            "Even if a student withdraws 48 hours before batch commencement, 100% of the ₹25,000 "
            "refundable hostel caution deposit is confiscated.",
            L(HD), "100% confiscation of caution deposit prior to occupancy is punitive.",
        ),
        make_mft(
            cat6, 2,
            "Mutual-fund SIP mandates of ₹45,000 execute after 24-hour pre-debit notification, "
            "and investors may pause or cancel online up to 2 working days before SIP date.",
            FAIR, "Within ₹1,00,000 RBI mutual-fund SIP threshold with 24h notice and online pause.",
        ),
        make_mft(
            cat6, 2,
            "Insurance premium e-mandates of ₹60,000 send a pre-debit alert 48 hours prior to "
            "debit and allow online mandate revocation through your insurer or bank app.",
            FAIR, "Within ₹1,00,000 RBI insurance category threshold with 48h notice and self-serve exit.",
        ),
        make_mft(
            cat6, 2,
            "Refundable bicycle-share deposits of ₹2,000 are credited back to your source UPI "
            "account within 3 working days of returning the cycle to any dock.",
            FAIR, "Prompt 3-working-day full deposit refund upon equipment return is fair.",
        ),
        make_mft(
            cat6, 3,
            "Tenants serving the agreed 30-day written notice receive 100% of their security "
            "deposit on the day keys are handed back, minus actual final electricity readings.",
            FAIR, "Same-day refund after standard 30-day notice minus metered electricity is fair.",
        ),
    ]

    return items
