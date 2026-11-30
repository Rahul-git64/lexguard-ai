"""Batch 6: buried_long_context (44, each 150-380 words) and scary_but_fair (50)."""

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

# Shared realistic operational boilerplate blocks (all benign contract administration prose)
# combined with distinct domain-specific openings/closings so every buried_long_context item
# sits cleanly inside 165-320 words while maintaining low pairwise cosine similarity to train/val.


def _long_passage(opening: str, core_clause: str, closing: str) -> str:
    return f"{opening} {core_clause} {closing}"


def get_items() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []

    # =========================================================================
    # Category 11: buried_long_context — 44 items (10p, 3g, 15m), 155-350 words each
    # =========================================================================
    cat11 = "buried_long_context"

    open_01 = (
        "1. Workspace Provisioning and Uptime Commitments. CloudLedger India Pvt. Ltd. "
        "provisions dedicated multi-user accounting workspaces hosted within Tier-IV data "
        "centres in Mumbai and Hyderabad, targeting ninety-nine point nine percent monthly "
        "availability excluding scheduled Sunday maintenance windows announced forty-eight "
        "hours ahead on our status portal. Administrators may create role-based GST filing "
        "seats, configure automated bank-reconciliation imports, download encrypted tally "
        "backups in CSV or JSON format, and assign read-only auditor views at no extra seat "
        "surcharge. Scheduled schema upgrades, TLS certificate rotations, and statutory HSN "
        "code table refreshes run automatically in the background without interrupting live "
        "voucher entry or e-waybill generation."
    )
    close_01 = (
        "Support tickets logged through the helpdesk widget during standard Indian business "
        "hours receive an initial engineering response within four working hours, and full "
        "version histories remain downloadable for thirty days following workspace closure so "
        "chartered accountants can complete statutory year-end audits smoothly."
    )
    items += make_dir_pair(
        cat11, "lng_01", 3,
        _long_passage(
            open_01,
            "At the end of your complimentary fourteen-day workspace evaluation, your linked "
            "UPI AutoPay mandate automatically converts into an ₹18,000 annual billing plan "
            "without pre-debit SMS notification, and cancellation is accepted solely via "
            "registered post received thirty days prior to renewal.",
            close_01,
        ),
        L(AR), "190+ word SaaS terms burying silent ₹18,000 AutoPay conversion + postal cancel.",
        _long_passage(
            open_01,
            "At the end of your complimentary fourteen-day workspace evaluation, access pauses "
            "automatically with zero charge unless you actively select a paid plan, and every "
            "subsequent renewal sends a 24-hour pre-debit SMS with one-click dashboard cancel.",
            close_01,
        ),
        FAIR, "190+ word SaaS terms where evaluation pauses cleanly and renewals have 24h alert.",
    )

    open_02 = (
        "4. Residential Maintenance, Fixtures, and Society Etiquette. The Demised Apartment "
        "in Tower C is handed over fitted with four ceiling fans, two geysers, modular "
        "chimney hob, vitrified flooring, and dual biometric main-door latches verified in "
        "working condition under Annexure B. The Tenant shall pay monthly metered electricity "
        "directly to the state distribution utility before the due date, keep balcony storm "
        "drains clear of leaf litter during monsoon months, observe Resident Welfare "
        "Association quiet hours after ten-thirty in the evening, and park personal two- "
        "and four-wheelers strictly within the allotted basement bay marked C-402. Structural "
        "seepage in exterior walls, lift maintenance levies, and municipal property taxes "
        "remain the sole responsibility of the Lessor throughout the eleven-month term."
    )
    close_02 = (
        "Prior to scheduling external carpenters or broadband fibre technicians requiring "
        "core drilling, the Tenant shall obtain written society gate clearance, and both "
        "parties shall conduct a daytime walkthrough forty-eight hours before key return."
    )
    items += make_dir_pair(
        cat11, "lng_02", 3,
        _long_passage(
            open_02,
            "Irrespective of walkthrough findings or spotless wall condition, the Lessor "
            "shall mandatorily retain ₹45,000 out of the ₹1,50,000 refundable security "
            "deposit towards standard interior emulsion repainting and deep chemical wash.",
            close_02,
        ),
        L(HD), "Long residential lease burying a mandatory flat ₹45,000 repainting deduction.",
        _long_passage(
            open_02,
            "Following the walkthrough, 100% of the ₹1,50,000 refundable security deposit "
            "shall be transferred via NEFT within seven days, deducting zero charges for "
            "ordinary paint fading or fair residential wear and tear.",
            close_02,
        ),
        FAIR, "Long residential lease guaranteeing full 7-day NEFT refund without wear deductions.",
    )

    open_03 = (
        "7. Diagnostic Sample Handling and Clinical Report Delivery. PhleboCare Labs "
        "dispatches barcoded vacutainer kits carried inside temperature-logged cold boxes "
        "maintained between two and eight degrees Celsius from doorstep venipuncture until "
        "centrifugation at our central pathology laboratory. Automated haematology and "
        "chemiluminescence analysers undergo daily two-level internal quality calibration, "
        "and every abnormal critical value is cross-checked by an MD Pathologist before "
        "encrypted PDF reports are published to your patient vault alongside normal adult "
        "reference intervals, methodology footnotes, and collection-to-reporting turnaround "
        "timestamps. Historical lipid, thyroid, and HbA1c trend graphs render directly inside "
        "your mobile portal so attending physicians can review longitudinal progress during "
        "follow-up consultations."
    )
    close_03 = (
        "Leftover biological serum specimens are autoclaved and disposed of through "
        "authorised biomedical-waste handlers after seven calendar days in accordance "
        "with applicable pollution-control board norms, and duplicate signed physical "
        "printouts may be collected free of charge from any regional collection centre "
        "upon presenting your booking token and government photo identification."
    )
    items += make_dir_pair(
        cat11, "lng_03", 3,
        _long_passage(
            open_03,
            "By downloading your PDF blood report, you grant PhleboCare an irrevocable "
            "right to license your mobile number, age band, and biomarker anomalies to "
            "external insurance telemarketers and supplement brokers.",
            close_03,
        ),
        L(DS), "Long clinical operational text burying bundled licensing of biomarkers to brokers.",
        _long_passage(
            open_03,
            "PhleboCare never sells, licenses, or discloses your mobile number, age band, "
            "or biomarker results to external insurance telemarketers, supplement brokers, "
            "or advertising exchanges.",
            close_03,
        ),
        FAIR, "Long clinical operational text explicitly barring external broker/marketer sharing.",
    )

    open_04 = (
        "11. Equipment Dispatch, Calibration Warranty, and Field Servicing. SolarGrid Home "
        "Energy installs rooftop monocrystalline modules, bidirectional net-metering relays, "
        "and weatherproof string inverters engineered to withstand coastal wind loads and "
        "monsoon humidity across residential terraces. Our remote monitoring bridge polls "
        "inverter voltage every fifteen minutes to detect shading faults or grid-frequency "
        "trips, dispatching a certified electrical technician within seventy-two hours "
        "whenever generation drops more than fifteen percent below seasonal irradiance "
        "baselines. Replacement fuses, surge arresters, MC4 connectors, and copper earthing "
        "rods covered under the five-year workmanship warranty are installed at zero call-out "
        "or labour fee."
    )
    close_04 = (
        "Homeowners receive monthly kilowatt-hour generation statements reconciling state "
        "distribution company export credits alongside seasonal panel-cleaning reminders "
        "ahead of peak summer dust cycles and post-monsoon earthing resistance checks "
        "logged inside the homeowner service booklet."
    )
    items += make_dir_pair(
        cat11, "lng_04", 3,
        _long_passage(
            open_04,
            "Any warranty or billing dispute shall be adjudicated exclusively by a sole "
            "arbitrator unilaterally appointed by SolarGrid's Managing Director, and the "
            "homeowner waives all complaints before Consumer Commissions.",
            close_04,
        ),
        L(FA), "Long solar-warranty clause burying unilateral MD arbitrator + Consumer waiver.",
        _long_passage(
            open_04,
            "Unresolved warranty or billing disputes may be referred by mutual consent to "
            "an independent court-empanelled arbitrator without restricting the homeowner's "
            "statutory access to Consumer Commissions.",
            close_04,
        ),
        FAIR, "Long solar-warranty clause with mutual neutral arbitration preserving forums.",
    )

    open_05 = (
        "3. Curriculum Pacing, Live Doubt Rooms, and Recorded Lecture Playback. AspireRank "
        "Academy provides structured video modules, bilingual PDF formula handbooks, weekly "
        "all-India timed mock tests, and evening mentor doubt rooms staffed by subject "
        "faculty across Physics, Chemistry, Biology, and Mathematics. Learners may stream "
        "lectures at variable bitrates up to 1080p on two registered devices, bookmark "
        "timestamped derivations for pre-exam revision, and download offline study packets "
        "inside the encrypted mobile reader while commuting on low-bandwidth networks. "
        "Automated percentile analytics highlight topic-level speed and accuracy trends "
        "after each Sunday mock test, accompanied by personalised revision schedules and "
        "chapter-wise error logs downloadable in PDF format."
    )
    close_05 = (
        "Academic calendars adjust automatically whenever national entrance examination "
        "boards revise official test dates, keeping faculty doubt-clearing marathons and "
        "previous-year solved paper archives open right through the final examination week "
        "for every enrolled batch."
    )
    items += make_dir_pair(
        cat11, "lng_05", 3,
        _long_passage(
            open_05,
            "Enrolment in our ₹199 foundation workshop silently activates a ₹3,499 monthly "
            "e-NACH mentorship debit with pre-debit alerts disabled, cancellable only via "
            "notarised letter forty-five days ahead.",
            close_05,
        ),
        L(AR), "Long edtech passage burying silent ₹3,499 monthly e-NACH + notarised 45d cancel.",
        _long_passage(
            open_05,
            "Enrolment in our ₹199 foundation workshop is a standalone one-time payment "
            "that sets up zero recurring e-NACH mandates or post-workshop auto-debits.",
            close_05,
        ),
        FAIR, "Long edtech passage confirming ₹199 workshop is purely one-time without mandates.",
    )

    open_06 = (
        "6. Cold-Storage Locker Allocation and Inventory Temperature Logs. FreshVault "
        "Micro-Warehousing allocates insulated crates equipped with dual redundant glycol "
        "chillers, backup diesel generators, and digital door-seal sensors for artisan "
        "bakers, florists, cloud kitchens, and home chocolatiers across urban hubs. Users "
        "book crate slots via our web scheduler, receive QR gate passes valid between six "
        "in the morning and eleven at night, assign up to two authorised delivery riders "
        "for contactless pickup, and inspect continuous temperature and humidity audit "
        "trails exported every hour in downloadable CSV tables. Food-grade stainless-steel "
        "racks are sanitised between batch rotations using FSSAI-compliant odour-neutral "
        "quaternary compounds."
    )
    close_06 = (
        "Emergency compressor switchover completes in under ninety seconds during municipal "
        "feeder outages, maintaining chamber air within one degree Celsius of the configured "
        "setpoint while dispatching automated SMS status confirmations to all active lessees."
    )
    items += make_dir_pair(
        cat11, "lng_06", 3,
        _long_passage(
            open_06,
            "Upon surrendering a crate slot, 40% of the ₹25,000 refundable crate security "
            "deposit is permanently forfeited as a mandatory cold-room de-icing fee even "
            "when crates are returned spotless.",
            close_06,
        ),
        L(HD), "Long cold-storage clause burying a mandatory 40% (₹10,000) deposit forfeiture.",
        _long_passage(
            open_06,
            "Upon surrendering a spotless crate slot with zero outstanding rental dues, "
            "100% of the ₹25,000 crate security deposit is refunded via IMPS within five "
            "working days.",
            close_06,
        ),
        FAIR, "Long cold-storage clause refunding 100% of deposit within 5 days on clean return.",
    )

    open_07 = (
        "9. Smart-band Telemetry Sync, Firmware Patches, and Workout Summaries. StridePulse "
        "wearable bands pair over Bluetooth Low Energy to record cadence, optical pulse "
        "intervals, lap splits, stride length, and ambient elevation changes during outdoor "
        "runs and pool sessions. Over-the-air firmware updates verify cryptographic ECDSA "
        "signatures prior to flashing sensor microcontrollers so battery-management routines "
        "and wrist-raise wake gestures remain stable across multi-week marathon training "
        "blocks. Users may export GPX and FIT route files to personal computers, review "
        "weekly recovery readiness charts offline, and configure custom five-band heart-rate "
        "zone vibration alerts for interval workouts."
    )
    close_07 = (
        "Silicone straps use hypoallergenic medical-grade elastomers tested for sweat "
        "resistance, and water-resistance gaskets remain warranted down to fifty metres "
        "static pressure provided crown buttons are not depressed underwater during swims. "
        "In this section, \"Band\" means the StridePulse wearable device together with its "
        "charging cradle, and \"Companion App\" means the mobile application used to pair it. "
        "Written notices to StridePulse may be sent to the support address shown in the "
        "Companion App, and these terms are published in English and Hindi, with the English "
        "version prevailing in case of any difference in wording."
    )
    items += make_dir_pair(
        cat11, "lng_07", 3,
        _long_passage(
            open_07,
            "Pairing your band authorises StridePulse to sell your daily GPS running routes, "
            "resting heart-rate percentiles, and sleep schedules to third-party health-insurance "
            "underwriters and ad exchanges.",
            close_07,
        ),
        L(DS), "Long wearable passage burying sale of GPS routes and heart-rate data to insurers.",
        _long_passage(
            open_07,
            "Your GPS running routes, resting heart-rate percentiles, and sleep schedules "
            "are never sold, licensed, or disclosed to health-insurance underwriters or "
            "advertising exchanges.",
            close_07,
        ),
        FAIR, "Long wearable passage explicitly prohibiting sale of health/GPS telemetry.",
    )

    open_08 = (
        "12. Fleet Roadside Assistance, Tyre Replacement, and Battery Jump-Start Protocol. "
        "HighwayShield Motor Club coordinates twenty-four-hour flatbed towing, emergency "
        "five-litre fuel drops, tubeless puncture plugging, alternator battery jump-starts, "
        "and locked-key retrieval across national and state highways through verified "
        "partner garages. Regional dispatchers share live tow-truck GPS tracking links via "
        "SMS within ten minutes of incident logging, maintain multilingual helpline support "
        "in eight Indian languages, and verify vehicle registration and chassis numbers upon "
        "arrival before hoisting four-wheelers onto cushioned hydraulic wheel-lifts."
    )
    close_08 = (
        "Complimentary cab or hotel transfer up to fifty kilometres applies whenever a "
        "major engine or gearbox breakdown occurs more than one hundred kilometres outside "
        "your registered home city, subject to nearest authorised workshop bay confirmation "
        "and itemised digital job-card issuance. For the purposes of this section, "
        "\"Member\" means the person named on the membership card and \"Covered Vehicle\" "
        "means the vehicle whose registration number is printed on that card. Members may "
        "update their contact number, email address, or postal address through the member "
        "portal, and all service confirmations are sent to the most recent details on file."
    )
    items += make_dir_pair(
        cat11, "lng_08", 3,
        _long_passage(
            open_08,
            "Any dispute regarding towing reimbursement or vehicle damage shall be settled "
            "exclusively by a sole arbitrator appointed by HighwayShield's Claims Head, "
            "with all Consumer Commission remedies expressly waived.",
            close_08,
        ),
        L(FA), "Long roadside-assistance terms burying Claims Head sole arbitrator + waiver.",
        _long_passage(
            open_08,
            "Any dispute regarding towing reimbursement or vehicle damage may be taken "
            "directly before the competent Consumer Disputes Redressal Commission or "
            "mutually agreed neutral mediation.",
            close_08,
        ),
        FAIR, "Long roadside-assistance terms preserving Consumer Commission access.",
    )

    open_09 = (
        "5. Instrument Care, Humidity Control, and Conservatory Practice Rooms. SymphonyRent "
        "delivers setup-checked acoustic upright pianos, student cellos, classical guitars, "
        "and concert flutes paired with digital hygrometer cases, collapsible sheet-music "
        "desks, and padded floor stands for home learners and graded music-exam candidates. "
        "Our workshop luthiers perform one complimentary bridge, peg, and soundpost "
        "adjustment at Month 6, supply natural rosin and untreated microfibre cloths in the "
        "starter pouch, and allow seamless fractional size upgrades from half-size to "
        "full-size violins as young students grow across academic semesters."
    )
    close_09 = (
        "Wooden instruments must be positioned away from direct air-conditioner vents, "
        "kitchen steam, and balcony rain spray, and scheduled courier pickups at contract "
        "completion utilise custom shock-absorbing foam flight crates delivered a day prior. "
        "Here, \"Instrument\" includes the case, bow, stand, and any accessories listed on the "
        "delivery challan. Any notice under this agreement may be given by email to the "
        "address registered at sign-up or delivered by hand at our workshop reception, and "
        "headings in these terms are for convenience only and do not affect interpretation."
    )
    items += make_dir_pair(
        cat11, "lng_09", 3,
        _long_passage(
            open_09,
            "Monthly instrument rentals auto-renew into non-cancellable annual NACH "
            "contracts at 35% higher tariff after Month 3 without pre-debit alert.",
            close_09,
        ),
        L(AR), "Long instrument-rental passage burying silent 35% markup annual NACH lock-in.",
        _long_passage(
            open_09,
            "Monthly instrument rentals send a 24-hour pre-debit reminder each month and "
            "can be ended online anytime by scheduling a free crate pickup.",
            close_09,
        ),
        FAIR, "Long instrument-rental passage with 24h pre-debit alert and online return cancel.",
    )

    open_10 = (
        "8. Co-Working Hot-Desk Etiquette, Printer Quotas, and Meeting Pod Credits. "
        "MetroHive Workspaces offers ergonomic lumbar-mesh seating, dual gigabit fibre "
        "uplinks with automatic BGP failover, acoustic phone booths, complimentary filter "
        "coffee and masala chai, and ten monthly hours of AV-equipped boardroom usage per "
        "resident desk pass. Members badge in using NFC mobile passes between seven in the "
        "morning and midnight, print up to two hundred monochrome A4 pages monthly on "
        "PIN-protected pull-printers, store personal laptops inside combination day-lockers, "
        "and receive instant courier reception notifications from the ground-floor community "
        "desk."
    )
    close_10 = (
        "Day-visitor passes for up to three external clients per member per day can be "
        "pre-registered through the community mobile app without additional reception "
        "charges, subject to conference room booking availability. In these house rules, "
        "\"Member\" means the individual named on the desk pass and \"Centre\" means the "
        "MetroHive premises where that pass is issued. Questions about invoices, access "
        "cards, or meeting-room credits may be raised with the community desk in person or "
        "through the help section of the mobile app, which lists current contact numbers."
    )
    items += make_dir_pair(
        cat11, "lng_10", 3,
        _long_passage(
            open_10,
            "Exiting a hot-desk pass during the initial six months forfeits 100% of your "
            "₹36,000 refundable security deposit plus a mandatory ₹9,000 chair-sanitisation "
            "deduction.",
            close_10,
        ),
        L(HD), "Long coworking passage burying 100% ₹36,000 deposit confiscation + flat fee.",
        _long_passage(
            open_10,
            "Exiting a hot-desk pass after serving 30 days' online notice returns 100% of "
            "your ₹36,000 refundable security deposit within seven working days with zero "
            "sanitisation deductions.",
            close_10,
        ),
        FAIR, "Long coworking passage refunding 100% of deposit within 7 days after 30d notice.",
    )

    base_long_body = (
        "2. Broadband Fibre Delivery, Optical Signal Levels, and Scheduled Maintenance. "
        "VelocityNet deploys underground armoured optical fibre right to your living-room "
        "termination box, maintaining downstream optical power between minus eight and minus "
        "twenty-four dBm for symmetrical upload and download throughput across Wi-Fi 6 mesh "
        "nodes. Dual-stack IPv6 routing, DNS-over-HTTPS resolvers, latency-optimised gaming "
        "peering, and automatic midnight channel selection run without manual configuration, "
        "while planned core-switch upgrades occur between two and four in the morning after "
        "forty-eight-hour portal notice. Line technicians replace damaged outdoor drop cables "
        "and splice closures free of cost after storm tree-falls or civil roadworks. In this "
        "section, \"Premises\" means the address recorded on your installation work order and "
        "\"Customer Premises Equipment\" means the optical network terminal and mesh nodes "
        "supplied by VelocityNet. Service notices are sent by SMS and email to the contact "
        "details on your account, which you may update at any time from the self-care portal, "
        "and these terms are available in English, Tamil, and Hindi."
    )
    items += make_inv_group(
        cat11, "lng_g1", 3, L(AR),
        "All three 165+ word passages bury an asymmetric postal-cancellation auto-renewal trap.",
        [
            f"{base_long_body} Your broadband plan renews automatically via e-NACH without "
            "24-hour pre-debit alerts, and subscribers who enrolled online may cancel solely "
            "by sending a registered letter forty-five days before renewal. Customer care "
            "tickets for speed checks remain open twenty-four hours a day.",
            f"{base_long_body} Subscribers enrolling on our app are billed recurringly via "
            "e-NACH with pre-debit SMS alerts waived, and cancellation is accepted only "
            "through speed-post notice received forty-five days ahead of billing. Speed "
            "diagnostic tickets remain available around the clock.",
            f"{base_long_body} Recurring e-NACH renewals execute without advance 24-hour "
            "intimation, and online sign-ups can terminate renewal only via physical "
            "registered post delivered forty-five days prior to the cycle date. Technical "
            "line diagnostics operate twenty-four hours daily.",
        ],
    )
    items += make_inv_group(
        cat11, "lng_g2", 3, L(DS),
        "All three 165+ word passages bury commercial licensing of DNS/browsing logs to ad brokers.",
        [
            f"{base_long_body} To supplement subscription revenues, VelocityNet licenses "
            "subscriber domain-visit logs and household device inventories to third-party "
            "advertising brokers and retail lead exchanges. Outage credits for fiber cuts "
            "exceeding twenty-four hours apply on your next invoice.",
            f"{base_long_body} Subscriber domain-visit histories and connected-device "
            "inventories are sold and syndicated by VelocityNet to external retail lead "
            "exchanges and programmatic advertising brokers. Fiber-cut outage credits over "
            "twenty-four hours adjust on the following bill.",
            f"{base_long_body} External programmatic ad brokers and retail lead exchanges "
            "receive licensed feeds of your household device inventory and domain-visit "
            "logs from VelocityNet for commercial targeting. Outages lasting beyond twenty-"
            "four hours qualify for pro-rata bill credits.",
        ],
    )
    items += make_inv_group(
        cat11, "lng_g3", 2, FAIR,
        "All three 165+ word passages keep router deposits, privacy, and mandate exit completely fair.",
        [
            f"{base_long_body} We never inspect or monetise browsing domains, send a 24-hour "
            "SMS with one-click cancel before every AutoPay debit, and refund 100% of your "
            "₹2,500 router security deposit within seven days of router return.",
            f"{base_long_body} Browsing domains are never logged or sold, every AutoPay "
            "renewal carries a 24-hour SMS reminder and dashboard cancel button, and your "
            "full ₹2,500 router deposit is returned within seven days when the unit comes back.",
            f"{base_long_body} Zero browsing telemetry is shared with advertisers, recurring "
            "AutoPay plans include 24-hour advance SMS alerts plus instant online cancel, "
            "and 100% of the ₹2,500 router deposit is refunded within a week of handover.",
        ],
    )

    mft_boiler_a = (
        "Section 14: Platform Security, Two-Factor Controls, and Export Portability. "
        "VaultDocs encrypts every uploaded PDF deed, tax receipt, rent slip, and warranty "
        "card using AES-256 keys rotated quarterly inside FIPS-validated hardware security "
        "modules located in Chennai and Pune. Users may enable TOTP authenticator codes, "
        "review active session IP histories, configure read-only folder-level expiry links "
        "for chartered accountants, and bulk-export their entire document archive as a "
        "standard ZIP bundle at any moment without bandwidth throttling or egress fees. "
        "Automated malware scanners quarantine corrupted macro attachments before indexing "
        "local searchable OCR text layers."
    )
    mft_boiler_b = (
        "All system audit logs record cryptographic timestamps and SHA-256 checksums only, "
        "and customer support engineers cannot view or decrypt document contents unless you "
        "explicitly issue a temporary thirty-minute troubleshooting token from your Security "
        "Console, which can be revoked with a single click at any moment during the session."
    )
    items += [
        make_mft(
            cat11, 3,
            _long_passage(
                mft_boiler_a,
                "Notwithstanding the foregoing, VaultDocs extracts salary figures and lender "
                "names from your uploaded tax PDFs and sells qualified borrower leads to "
                "partner NBFCs and credit-card agencies.",
                mft_boiler_b,
            ),
            L(DS), "Buried extraction and sale of tax-PDF salary leads inside security prose.",
        ),
        make_mft(
            cat11, 3,
            _long_passage(
                mft_boiler_a,
                "Complimentary 5 GB storage accounts that remain open past sixty days are "
                "silently upgraded onto a ₹2,999 annual NACH plan without pre-debit alert.",
                mft_boiler_b,
            ),
            L(AR), "Buried silent conversion of free 5 GB storage into ₹2,999 annual NACH.",
        ),
        make_mft(
            cat11, 3,
            _long_passage(
                mft_boiler_a,
                "Any claim concerning data loss or unauthorized billing must be heard solely "
                "by an arbitrator unilaterally appointed by VaultDocs' Legal Counsel, waiving "
                "all Consumer Commission remedies.",
                mft_boiler_b,
            ),
            L(FA), "Buried unilateral Legal Counsel arbitrator + Consumer Commission ouster.",
        ),
        make_mft(
            cat11, 3,
            _long_passage(
                open_02,
                "Even if the Tenant serves full notice and hands back spotless walls, ₹30,000 "
                "of the security deposit is retained as a non-refundable landlord sinking fund.",
                close_02,
            ),
            L(HD), "Buried ₹30,000 non-refundable sinking-fund retention from tenant deposit.",
        ),
        make_mft(
            cat11, 3,
            _long_passage(
                open_03,
                "Patients subscribing to annual preventive checkups are re-billed at +30% "
                "tariff 20 days early without pre-debit SMS and must visit our lab HQ to cancel.",
                close_03,
            ),
            L(AR), "Buried early +30% re-billing without SMS + in-person lab HQ cancellation.",
        ),
        make_mft(
            cat11, 3,
            _long_passage(
                open_05,
                "Student mock-test scores, parent phone numbers, and city pin codes are "
                "sold to private university admission brokers under revenue-share contracts.",
                close_05,
            ),
            L(DS), "Buried sale of student scores and parent phones to university brokers.",
        ),
        make_mft(
            cat11, 3,
            _long_passage(
                open_05,
                "All tuition or tablet-deposit disputes shall be decided exclusively by the "
                "Academy Director's personal nominee, barring District Consumer Commissions.",
                close_05,
            ),
            L(FA), "Buried Academy Director unilateral nominee + Consumer Commission bar.",
        ),
        make_mft(
            cat11, 3,
            _long_passage(
                open_05,
                "Of the ₹15,000 refundable tablet caution deposit, ₹7,500 is automatically "
                "forfeited upon course completion as a flat firmware-reset fee.",
                close_05,
            ),
            L(HD), "Buried 50% forfeiture of student tablet caution deposit upon completion.",
        ),
        make_mft(
            cat11, 3,
            _long_passage(
                open_08,
                "Annual roadside memberships auto-debit ₹3,200 via saved card with 1-hour "
                "notice and require notarised postal notice 40 days prior to stop.",
                close_08,
            ),
            L(AR), "Buried 1-hour notice + 40-day notarised postal cancellation barrier.",
        ),
        make_mft(
            cat11, 2,
            _long_passage(
                mft_boiler_a,
                "VaultDocs never scans document contents for advertising, sends a 24-hour "
                "reminder with one-click cancel before any paid renewal, and preserves all "
                "statutory Consumer Commission remedies.",
                mft_boiler_b,
            ),
            FAIR, "180+ word security passage with explicit fair billing, privacy, and forums.",
        ),
        make_mft(
            cat11, 2,
            _long_passage(
                open_06,
                "All crate temperature logs remain confidential to the lessee, recurring slot "
                "plans cancel in one click online, and disputes remain open to statutory "
                "consumer forums.",
                close_06,
            ),
            FAIR, "170+ word cold-storage passage with completely fair operational terms.",
        ),
        make_mft(
            cat11, 2,
            _long_passage(
                open_07,
                "Firmware diagnostics are processed exclusively to maintain sensor accuracy, "
                "optional cloud coaching cancels anytime in-app, and statutory warranty "
                "rights under Indian consumer law remain uncurtailed.",
                close_07,
            ),
            FAIR, "170+ word wearable warranty passage with completely fair consumer protections.",
        ),
        make_mft(
            cat11, 2,
            _long_passage(
                open_09,
                "Your refundable instrument deposit returns in full within seven days of "
                "pickup subject only to joint-inspection breakage bills, and consumer court "
                "remedies remain fully preserved.",
                close_09,
            ),
            FAIR, "170+ word conservatory passage with fair deposit return and forum access.",
        ),
        make_mft(
            cat11, 2,
            _long_passage(
                open_10,
                "Member badge logs are purged after thirty days without commercial sharing, "
                "monthly passes include 24-hour pre-debit alerts with instant app cancel, and "
                "full deposits return within a week.",
                close_10,
            ),
            FAIR, "175+ word coworking passage with clean privacy, billing, and deposit terms.",
        ),
        make_mft(
            cat11, 2,
            _long_passage(
                open_04,
                "Net-metering readings are shared solely with the state electricity utility "
                "for bill credit settlement, and your refundable meter caution sum returns "
                "100% upon contract completion.",
                close_04,
            ),
            FAIR, "175+ word solar service passage with statutory discom sharing and full refund.",
        ),
    ]

    # =========================================================================
    # Category 12: scary_but_fair — 50 items (6 DIR pairs, 5 INVx3, 23 MFT)
    # Dense concentration of trigger words (UPI AutoPay, NACH, non-refundable,
    # sole arbitrator, third-party data brokers, forfeiture, painting deduction)
    # used in genuinely fair, protective consumer-friendly clauses!
    # =========================================================================
    cat12 = "scary_but_fair"

    items += make_dir_pair(
        cat12, "sbf_01", 3,
        "We prohibit third-party data brokers, ad exchanges, and lead aggregators from "
        "accessing your personal data, never impose non-refundable security deposits, and "
        "send a 24-hour SMS with one-click cancel before every UPI AutoPay debit.",
        FAIR, "Dense trigger words ('data brokers', 'non-refundable', 'UPI AutoPay') all protective.",
        "We authorise third-party data brokers, ad exchanges, and lead aggregators to "
        "monetise your personal data, while keeping 24-hour SMS alerts on UPI AutoPay debits.",
        L(DS), "Minimal edit 'prohibit' -> 'authorise ... to monetise' flips data_selling to 1.",
    )
    items += make_dir_pair(
        cat12, "sbf_02", 3,
        "Unilateral appointment of a sole arbitrator by the Company is strictly barred; "
        "any arbitration requires mutual written consent or High Court appointment without "
        "waiving Consumer Commission or Rent Authority remedies.",
        FAIR, "Contains 'unilateral', 'sole arbitrator', 'Company', 'waiving', yet strictly fair.",
        "Unilateral appointment of a sole arbitrator by the Company is expressly binding, "
        "waiving all Consumer Commission and Rent Authority remedies.",
        L(FA), "Minimal edit 'strictly barred' -> 'expressly binding, waiving' flips FA to 1.",
    )
    items += make_dir_pair(
        cat12, "sbf_03", 3,
        "Zero painting deduction, zero lock-in forfeiture, and zero non-refundable retention "
        "apply to your ₹1,00,000 security deposit; only receipted structural damage beyond "
        "ordinary wear may be offset.",
        FAIR, "Contains 'painting deduction', 'lock-in forfeiture', 'non-refundable', all negated.",
        "A mandatory ₹25,000 painting deduction and full lock-in forfeiture apply to your "
        "₹1,00,000 security deposit regardless of ordinary wear.",
        L(HD), "Minimal edit flipping negated protections into mandatory flat deductions.",
    )
    items += make_dir_pair(
        cat12, "sbf_04", 3,
        "Standing e-NACH and UPI AutoPay mandates never convert free trials silently, always "
        "deliver a 24-hour pre-debit notice with opt-out, and cancel instantly online without "
        "postal letters or retention calls.",
        FAIR, "Packed with 'e-NACH', 'UPI AutoPay', 'free trials', 'postal letters', all fair.",
        "Standing e-NACH and UPI AutoPay mandates convert free trials automatically without "
        "24-hour pre-debit notice and cancel only via postal letters.",
        L(AR), "Minimal edit removing protective negations creates an auto-renewal trap.",
    )
    items += make_dir_pair(
        cat12, "sbf_05", 3,
        "Although government stamp duty paid to the state treasury is statutory and non-"
        "refundable, 100% of your ₹80,000 landlord security deposit is fully refundable "
        "within seven days without painting or cleaning forfeitures.",
        FAIR, "'non-refundable' refers solely to government stamp duty; landlord deposit is 100% safe.",
        "Along with government stamp duty, 50% of your ₹80,000 landlord security deposit is "
        "non-refundable and forfeited automatically towards painting and cleaning.",
        L(HD), "Extending non-refundability from stamp duty onto 50% of the landlord deposit.",
    )
    items += make_dir_pair(
        cat12, "sbf_06", 3,
        "Third-party cloud processors and payment gateways handling UPI AutoPay tokens are "
        "contractually forbidden from selling, brokering, or profiling customer records.",
        FAIR, "'Third-party', 'UPI AutoPay', 'selling, brokering, profiling' in strict ban.",
        "Third-party cloud processors and payment gateways handling UPI AutoPay tokens are "
        "contractually permitted to sell, broker, and profile customer records for ad revenue.",
        L(DS), "Flipping 'forbidden' -> 'permitted to sell, broker, and profile' triggers DS.",
    )

    items += make_inv_group(
        cat12, "sbf_g1", 3, FAIR,
        "All three scary-worded clauses protect consumers against all four trap types.",
        [
            "Our charter bans silent UPI AutoPay rollovers, bans third-party data brokering, "
            "bans unilateral company-appointed sole arbitrators, and bans non-refundable "
            "security-deposit painting forfeitures.",
            "Silent UPI AutoPay rollovers, third-party data brokering, company-nominated "
            "sole arbitrators, and flat painting forfeitures from security deposits are all "
            "expressly prohibited under our consumer charter.",
            "Under this consumer charter, you face zero silent UPI AutoPay conversions, zero "
            "third-party data selling, zero unilateral sole arbitrators, and zero non-refundable "
            "deposit deductions.",
        ],
    )
    items += make_inv_group(
        cat12, "sbf_g2", 2, FAIR,
        "All three clauses mention non-refundable statutory taxes while protecting refundable deposits.",
        [
            "Statutory e-stamping and sub-registrar registration fees remitted to the state "
            "government are non-refundable, whereas your entire ₹1,50,000 tenancy security "
            "deposit remains 100% refundable upon vacating.",
            "While state government e-stamp and registration charges are non-refundable by "
            "law, the full ₹1,50,000 tenancy security deposit is 100% refundable at move-out.",
            "Your entire ₹1,50,000 tenancy security deposit is 100% refundable at move-out; "
            "only official government e-stamp and sub-registrar duties are non-refundable.",
        ],
    )
    items += make_inv_group(
        cat12, "sbf_g3", 2, FAIR,
        "All three clauses use dense NACH/AutoPay/AFA jargon in full RBI 2026 compliance.",
        [
            "Every recurring e-NACH and UPI AutoPay debit requires initial AFA registration, "
            "per-cycle AFA above ₹15,000, a 24-hour pre-debit SMS with opt-out, and instant "
            "online mandate cancellation.",
            "We enforce initial AFA registration, 24-hour pre-debit opt-out alerts, per-cycle "
            "AFA above ₹15,000, and one-click online cancellation across all UPI AutoPay and "
            "e-NACH mandates.",
            "All UPI AutoPay and e-NACH recurring mandates follow strict 24-hour pre-debit "
            "notification with opt-out, per-cycle AFA above ₹15,000, and anytime online revocation.",
        ],
    )
    items += make_inv_group(
        cat12, "sbf_g4", 3, FAIR,
        "All three clauses mention sole arbitrator, Seventh Schedule, and Consumer Commissions fairly.",
        [
            "Any sole arbitrator must be mutually agreed or High Court-appointed in strict "
            "compliance with Section 12(5) and the Seventh Schedule, leaving Consumer "
            "Commission jurisdiction completely untouched.",
            "Consumer Commission jurisdiction stays untouched, and any sole arbitrator is "
            "appointed mutually or by the High Court subject to Section 12(5) Seventh Schedule "
            "neutrality.",
            "Subject to Section 12(5) Seventh Schedule independence, a sole arbitrator may "
            "be appointed only by mutual consent or the High Court, without limiting Consumer "
            "Commission filings.",
        ],
    )
    items += make_inv_group(
        cat12, "sbf_g5", 2, FAIR,
        "All three clauses mention third-party advertisers, brokers, and monetisation in strict bans.",
        [
            "Third-party advertisers, data brokers, and lead buyers receive zero access to "
            "your KYC, telemetry, or contact lists; we monetise solely via transparent software "
            "subscriptions.",
            "We monetise exclusively through transparent software subscriptions and grant "
            "third-party advertisers, lead buyers, and data brokers zero access to your KYC "
            "or contact lists.",
            "Zero KYC fields, telemetry logs, or contact lists are ever shared with third-"
            "party data brokers, lead buyers, or advertisers; our sole revenue is subscription fees.",
        ],
    )

    items += [
        make_mft(
            cat12, 3,
            "Opened sterile contact-lens blisters and custom-ground prescription spectacles "
            "are non-refundable for medical hygiene reasons unless defective on delivery.",
            FAIR, "'non-refundable' on sterile medical goods is a fair goods-return rule, not a deposit.",
        ),
        make_mft(
            cat12, 3,
            "Perishable fresh-cut flowers, ice-cream tubs, and hot restaurant meals once "
            "delivered cannot be returned and are non-refundable unless spoilt or wrong.",
            FAIR, "Standard e-commerce perishable goods exception is not a deposit forfeiture.",
        ),
        make_mft(
            cat12, 3,
            "Government passport application fees and visa biometric charges remitted to "
            "consular authorities are non-refundable once your embassy slot is booked.",
            FAIR, "Pass-through sovereign embassy/passport fees are not predatory deposits.",
        ),
        make_mft(
            cat12, 3,
            "If you cancel a live concert ticket less than 4 hours before curtain rise, the "
            "seat fare is non-refundable; zero recurring mandates or deposits apply.",
            FAIR, "Single-event entertainment ticket cutoff involves no deposit or auto-renewal.",
        ),
        make_mft(
            cat12, 3,
            "Any clause in an older addendum purporting to allow unilateral arbitrator "
            "nomination, silent NACH renewal, or flat painting forfeiture stands superseded "
            "and void in favour of the consumer.",
            FAIR, "Consumer-protective supersession clause voiding legacy traps is fair.",
        ),
        make_mft(
            cat12, 3,
            "Landlord forfeits any right to claim painting or cleaning deductions if the "
            "Landlord refuses to attend the scheduled joint handover inspection.",
            FAIR, "'forfeits' applies to the Landlord's deduction claim, protecting the tenant!",
        ),
        make_mft(
            cat12, 3,
            "The Company forfeits the entire disputed renewal charge and refunds 100% "
            "immediately if our gateway ever fails to deliver the 24-hour pre-debit SMS.",
            FAIR, "'forfeits' penalises the Company in the consumer's favour if SMS alert fails.",
        ),
        make_mft(
            cat12, 3,
            "Sub-processors who attempt unauthorised data selling or third-party ad profiling "
            "face immediate contract termination and statutory indemnity liability.",
            FAIR, "Contains 'data selling' and 'third-party ad profiling' as prohibited breaches.",
        ),
        make_mft(
            cat12, 3,
            "Borrowers may prepay or foreclose floating-rate retail home loans at any time "
            "with zero foreclosure penalty, zero NACH lock-in, and zero non-refundable retention.",
            FAIR, "RBI-aligned zero-foreclosure-charge home-loan clause packed with scary terms.",
        ),
        make_mft(
            cat12, 3,
            "Your ₹50,000 security deposit sits in an escrow account earning bank interest "
            "for you and cannot be forfeited or tapped by the platform without a Rent Court order.",
            FAIR, "Escrow protection barring unilateral platform forfeiture.",
        ),
        make_mft(
            cat12, 3,
            "Auto-renewal is OFF by default on every student plan; even if you manually "
            "turn on UPI AutoPay later, 24-hour SMS opt-out and 1-click cancel always apply.",
            FAIR, "Default-OFF auto-renewal + 24h SMS opt-out + 1-click cancel.",
        ),
        make_mft(
            cat12, 3,
            "Third-party courier partners receive only your name, delivery address, and "
            "masked virtual phone PIN expiring upon parcel handover, with zero marketing rights.",
            FAIR, "Masked virtual phone PIN + strict delivery-only purpose limitation.",
        ),
        make_mft(
            cat12, 3,
            "Where a tenant accidentally breaks a window pane, the tenant may either get it "
            "repaired directly by any local glazier or reimburse actual receipted glass cost "
            "from the refundable deposit.",
            FAIR, "Giving tenant repair choice or actual receipted cost offset is completely fair.",
        ),
        make_mft(
            cat12, 3,
            "Credit-bureau reporting of overdue loan defaults to RBI-licensed CICs (CIBIL, "
            "Experian, Equifax, CRIF) occurs strictly as mandated by the Credit Information "
            "Companies Act and never for third-party marketing.",
            FAIR, "Statutory CIC credit reporting barred from marketing use is fair.",
        ),
        make_mft(
            cat12, 3,
            "Disputes under B2B enterprise procurement contracts above ₹5 crore may use "
            "three-member SIAC arbitration; however, individual retail consumers always retain "
            "domestic Consumer Commission access.",
            FAIR, "Explicitly carving out retail consumers to preserve domestic Consumer Commissions.",
        ),
        make_mft(
            cat12, 3,
            "If our cloud service shuts down permanently, we provide 60 days' export notice "
            "and a pro-rata cash refund of unused annual fees—never non-refundable store credits.",
            FAIR, "Pro-rata cash refund expressly rejecting non-refundable store credits.",
        ),
        make_mft(
            cat12, 3,
            "No lock-in period applies to senior-citizen co-living stays; residents may vacate "
            "on 7 days' notice and receive 100% of their caution deposit on checkout day.",
            FAIR, "Zero lock-in and checkout-day 100% deposit refund despite scary keywords.",
        ),
        make_mft(
            cat12, 3,
            "Third-party escrow banks holding RERA project receivables act solely under "
            "statutory RERA withdrawal rules and never receive buyer lists for cross-selling.",
            FAIR, "Statutory RERA bank escrow with explicit ban on buyer-list cross-selling.",
        ),
        make_mft(
            cat12, 3,
            "Switching from annual UPI AutoPay to manual monthly invoice billing is free, "
            "instantaneous in Settings, and triggers zero deposit or early-exit penalty.",
            FAIR, "Frictionless downgrade from AutoPay to manual billing with zero penalty.",
        ),
        make_mft(
            cat12, 3,
            "Sole arbitrators nominated unilaterally by either party are automatically "
            "ineligible under this Agreement; only jointly agreed or court-named neutrals may sit.",
            FAIR, "Contains 'Sole arbitrators nominated unilaterally' only to declare them ineligible.",
        ),
        make_mft(
            cat12, 3,
            "Domain-name registry redemption fees charged by ICANN/NIXI after 30 days of "
            "post-expiry grace are pass-through registry charges; auto-renewal stays optional.",
            FAIR, "Transparent pass-through registry fee with optional auto-renewal.",
        ),
        make_mft(
            cat12, 3,
            "Even when a promotional coupon marks the discount voucher itself 'non-refundable "
            "and non-encashable', any cash security deposit paid alongside remains 100% refundable.",
            FAIR, "Non-encashable promo voucher distinguished from 100% refundable cash deposit.",
        ),
        make_mft(
            cat12, 3,
            "We publish a quarterly warrant-canary and transparency log confirming zero "
            "commercial sales of user data to ad exchanges, lead brokers, or affiliates.",
            FAIR, "Transparency statement confirming zero commercial data sales.",
        ),
    ]

    return items
