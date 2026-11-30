"""Curated consumer-friendly contrast pairs and negated hard negatives for Indian contracts."""

from __future__ import annotations

# Tuple schema: (id, template_family, is_negated_safe, category_hint, text)
# Every row here has all 4 predatory labels == 0 and is_hard_negative == True.
HARD_NEGATIVE_INDIAN_CLAUSES: list[tuple[str, str, bool, str, str]] = [
    # =========================================================================
    # A. FAIR AUTO-RENEWAL CONTRAST PAIRS (>= 40 clauses; here 45 clauses)
    # =========================================================================
    (
        "ind_hn_ar_001",
        "fam_ar_ott_stream",
        True,
        "fair_auto_renewal",
        "CineBharat Plus sends a mandatory RBI-compliant SMS and email pre-debit notification at least "
        "24 hours before any INR 1,499 UPI AutoPay renewal, and you can cancel with one tap in Account "
        "Settings without penalty.",
    ),
    (
        "ind_hn_ar_002",
        "fam_ar_gym_nach",
        True,
        "fair_auto_renewal",
        "Your 14-day IronPulse Fitness trial ends automatically at ₹0 unless you actively opt in to a "
        "paid plan; e-NACH mandates can be paused or revoked anytime inside the mobile app with no "
        "branch visit required.",
    ),
    (
        "ind_hn_ar_003",
        "fam_ar_edtech_trial",
        True,
        "fair_auto_renewal",
        "VidyaRank Pro demo lectures require no payment method upfront and never auto-convert into a "
        "paid annual subscription without your separate post-trial checkout confirmation.",
    ),
    (
        "ind_hn_ar_004",
        "fam_ar_saas_gst",
        False,
        "fair_auto_renewal",
        "VyaparCloud sends an invoice reminder 7 days and a pre-debit opt-out link 24 hours before "
        "annual renewal of INR 9,999 plus GST, with instant self-service cancellation and pro-rata "
        "refund within 14 days.",
    ),
    (
        "ind_hn_ar_005",
        "fam_ar_matrimony_gold",
        True,
        "fair_auto_renewal",
        "ShubhMilan Gold memberships do not auto-renew by default; if you enable UPI AutoPay, you "
        "receive a 24-hour advance debit alert and may cancel online in two clicks at any hour.",
    ),
    (
        "ind_hn_ar_006",
        "fam_ar_credit_tracker",
        True,
        "fair_auto_renewal",
        "Checking your credit report on FinShield is completely free and never enrolls your card or UPI "
        "ID in any recurring monthly standing instruction.",
    ),
    (
        "ind_hn_ar_007",
        "fam_ar_broadband_lock",
        True,
        "fair_auto_renewal",
        "When your 6-month SwiftNet promotional fiber pack concludes, billing stops unless you select a "
        "renewal plan in the app; autopay can be cancelled online without visiting a warehouse.",
    ),
    (
        "ind_hn_ar_008",
        "fam_ar_wellness_app",
        True,
        "fair_auto_renewal",
        "PranaMind notifies you 48 hours and 24 hours prior to any INR 2,999 UPI AutoPay debit with a "
        "direct one-click cancellation link, and full refunds apply if cancelled within 7 days of charge.",
    ),
    (
        "ind_hn_ar_009",
        "fam_ar_news_paywall",
        False,
        "fair_auto_renewal",
        "Deccan Ledger Digital emails a renewal notice 5 days in advance and an RBI 24-hour pre-debit "
        "alert; subscribers can cancel instantly from their profile page with pro-rata refund of unused "
        "months.",
    ),
    (
        "ind_hn_ar_010",
        "fam_ar_grocery_vip",
        True,
        "fair_auto_renewal",
        "Applying a free-delivery coupon at checkout never activates KiranaSwift VIP autopay; paid "
        "memberships require explicit UPI PIN authentication and offer instant in-app cancellation.",
    ),
    (
        "ind_hn_ar_011",
        "fam_ar_cloud_backup",
        True,
        "fair_auto_renewal",
        "BharatVault storage plans renew month-to-month with no lock-in window; we send a 24-hour pre-"
        "debit NACH alert and let you cancel online anytime without speaking to retention staff.",
    ),
    (
        "ind_hn_ar_012",
        "fam_ar_cowork_pass",
        True,
        "fair_auto_renewal",
        "WorkNest day and trial passes expire cleanly without recurring e-NACH charges, and monthly "
        "members can turn off auto-renewal directly from the member dashboard up to 24 hours before "
        "billing.",
    ),
    (
        "ind_hn_ar_013",
        "fam_ar_astro_sub",
        True,
        "fair_auto_renewal",
        "Paying Rs. 11 for a single NakshatraLive consultation is a one-time UPI transaction and does "
        "not create any weekly recurring mandate.",
    ),
    (
        "ind_hn_ar_014",
        "fam_ar_music_ring",
        True,
        "fair_auto_renewal",
        "Your 30-day caller-tune trial terminates automatically at zero cost unless you reply YES to our "
        "24-hour renewal SMS; one-click deactivation is available in the app.",
    ),
    (
        "ind_hn_ar_015",
        "fam_ar_gaming_pass",
        False,
        "fair_auto_renewal",
        "KhelArena sends a 24-hour pre-debit notification with a single-tap opt-out button before each "
        "INR 799 cycle, and cancelling takes effect immediately for the upcoming period.",
    ),
    (
        "ind_hn_ar_016",
        "fam_ar_pet_box",
        True,
        "fair_auto_renewal",
        "Ordering the puppy starter box involves no hidden subscription; if you later choose monthly "
        "delivery, e-NACH debits carry a 24-hour advance SMS alert and one-click web cancellation.",
    ),
    (
        "ind_hn_ar_017",
        "fam_ar_tax_filing",
        True,
        "fair_auto_renewal",
        "Filing your ITR on TaxMitra Assisted is a standalone annual purchase of INR 999 and never "
        "stores a recurring auto-debit mandate on your card or UPI handle.",
    ),
    (
        "ind_hn_ar_018",
        "fam_ar_english_tutor",
        True,
        "fair_auto_renewal",
        "BhashaFluent sends an SMS opt-out link 24 hours before any quarterly INR 4,500 UPI AutoPay "
        "debit, and students can cancel in-app without calling customer care.",
    ),
    (
        "ind_hn_ar_019",
        "fam_ar_demat_prime",
        True,
        "fair_auto_renewal",
        "TradeVriksh trial accounts revert to the free zero-AMC tier unless you explicitly approve the "
        "Rs. 2,999 Prime plan; renewal reminders arrive 48 and 24 hours ahead with instant online opt-"
        "out.",
    ),
    (
        "ind_hn_ar_020",
        "fam_ar_antivirus_in",
        True,
        "fair_auto_renewal",
        "KavachSec keeps auto-renewal switched off by default; users who opt into UPI AutoPay receive a "
        "24-hour pre-debit alert and a 15-day full-refund guarantee after any renewal charge.",
    ),
    (
        "ind_hn_ar_021",
        "fam_ar_diet_coach",
        True,
        "fair_auto_renewal",
        "NutriSutra's 10-day plan is a one-time Rs. 499 payment with no recurring NACH mandate and no "
        "written notice required to end participation.",
    ),
    (
        "ind_hn_ar_022",
        "fam_ar_audiobook_in",
        False,
        "fair_auto_renewal",
        "KathaStream provides a prominent Cancel Membership button on the home profile screen from day "
        "one, sends a 24-hour RBI pre-debit notification before INR 1,199 billing, and refunds unused "
        "quarters.",
    ),
    (
        "ind_hn_ar_023",
        "fam_ar_car_wash",
        True,
        "fair_auto_renewal",
        "Booking a Rs. 99 trial car wash does not enroll you in monthly e-NACH billing; recurring care "
        "plans require separate AFA authentication and cancel instantly inside the app.",
    ),
    (
        "ind_hn_ar_024",
        "fam_ar_water_purifier",
        True,
        "fair_auto_renewal",
        "AquaShuddhi monthly rentals have zero lock-in renewal, send 24-hour pre-debit UPI alerts, and "
        "can be cancelled online with free doorstep device pickup.",
    ),
    (
        "ind_hn_ar_025",
        "fam_ar_kids_coding",
        True,
        "fair_auto_renewal",
        "Attending CodeJunior's free workshop carries no payment mandate and never triggers automatic "
        "quarterly UPI debits.",
    ),
    (
        "ind_hn_ar_026",
        "fam_ar_pharma_plus",
        True,
        "fair_auto_renewal",
        "Dawakhana CarePlus sends an RBI-mandated pre-transaction alert 24 hours before each INR 699 "
        "debit and lets you cancel or revoke UPI AutoPay directly in-app or in your UPI app.",
    ),
    (
        "ind_hn_ar_027",
        "fam_ar_resume_pro",
        True,
        "fair_auto_renewal",
        "Paying Rs. 29 to export your PDF resume is a single transaction with zero recurring monthly "
        "charges.",
    ),
    (
        "ind_hn_ar_028",
        "fam_fair_ar_upi_01",
        False,
        "fair_auto_renewal",
        "In accordance with the RBI Digital Payments E-mandate Framework 2026, SwaraMusic sends a pre-"
        "debit notification at least 24 hours prior to every Rs. 149 UPI AutoPay deduction with a one-"
        "click pause or cancel option.",
    ),
    (
        "ind_hn_ar_029",
        "fam_fair_ar_upi_01",
        True,
        "fair_auto_renewal",
        "Recurring payments above INR 15,000 on SwaraStudio Enterprise never execute automatically and "
        "always require fresh per-transaction Additional Factor of Authentication (AFA).",
    ),
    (
        "ind_hn_ar_030",
        "fam_fair_ar_upi_02",
        False,
        "fair_auto_renewal",
        "Subscribers may cancel their Rs. 599/month CloudKhata subscription online through the same "
        "web or mobile flow used at sign-up, effective immediately before the next billing date.",
    ),
    (
        "ind_hn_ar_031",
        "fam_fair_ar_upi_02",
        True,
        "fair_auto_renewal",
        "CloudKhata imposes no cancellation fee, no retention phone call, and no minimum notice window "
        "to stop upcoming e-NACH renewals.",
    ),
    (
        "ind_hn_ar_032",
        "fam_fair_ar_upi_03",
        False,
        "fair_auto_renewal",
        "If an accidental renewal debit of INR 1,999 occurs after you request cancellation, LearnSphere "
        "credits a 100% refund back to your original UPI account within 3 business days.",
    ),
    (
        "ind_hn_ar_033",
        "fam_fair_ar_upi_03",
        True,
        "fair_auto_renewal",
        "LearnSphere free 7-day trials do not collect UPI AutoPay or card details and expire silently "
        "unless you choose to purchase a plan.",
    ),
    (
        "ind_hn_ar_034",
        "fam_fair_ar_upi_04",
        False,
        "fair_auto_renewal",
        "Every standing instruction registered with NiveshSIP includes a 24-hour pre-debit email and SMS "
        "intimation plus instant post-debit confirmation and self-serve revocation.",
    ),
    (
        "ind_hn_ar_035",
        "fam_fair_ar_upi_04",
        True,
        "fair_auto_renewal",
        "We never convert promotional or discounted packs into higher-tariff autopay subscriptions "
        "without your explicit fresh mandate registration.",
    ),
    (
        "ind_hn_ar_036",
        "fam_fair_ar_upi_05",
        False,
        "fair_auto_renewal",
        "Members of YogaSetu Live receive an opt-out link 36 hours before quarterly billing of Rs. 1,200 "
        "and can cancel anytime from Settings -> Billing with immediate confirmation.",
    ),
    (
        "ind_hn_ar_037",
        "fam_fair_ar_upi_05",
        True,
        "fair_auto_renewal",
        "Deleting your YogaSetu account automatically cancels any active subscription and revokes our "
        "merchant UPI AutoPay mandate so no future debits occur.",
    ),
    (
        "ind_hn_ar_038",
        "fam_fair_ar_upi_06",
        False,
        "fair_auto_renewal",
        "PaperMint Magazines sends a clear renewal quote 10 days ahead and a 24-hour RBI pre-debit SMS; "
        "annual renewals cancelled within 14 days of charge receive a full INR 1,800 refund.",
    ),
    (
        "ind_hn_ar_039",
        "fam_fair_ar_upi_07",
        True,
        "fair_auto_renewal",
        "FreshBasket Milk Club lets you pause, modify, or cancel recurring wallet auto-top-ups instantly "
        "in the app up until 10:00 PM the night before delivery without penalty.",
    ),
    (
        "ind_hn_ar_040",
        "fam_fair_ar_upi_08",
        False,
        "fair_auto_renewal",
        "HostBharat domains keep automatic renewal optional at checkout, send 30-day, 7-day, and 24-hour "
        "pre-debit alerts, and allow single-click auto-renew toggling per domain.",
    ),
    (
        "ind_hn_ar_041",
        "fam_fair_ar_upi_09",
        True,
        "fair_auto_renewal",
        "DocuSignet India never requires postal letters, couriered KYC forms, or call-center approvals "
        "to cancel a subscription created online.",
    ),
    (
        "ind_hn_ar_042",
        "fam_fair_ar_upi_10",
        False,
        "fair_auto_renewal",
        "Before debiting INR 899 under your quarterly DesignMitra UPI mandate, we dispatch a 24-hour "
        "advance notification containing the exact amount, debit date, and instant cancellation link.",
    ),
    (
        "ind_hn_ar_043",
        "fam_fair_ar_upi_11",
        True,
        "fair_auto_renewal",
        "Free student trials on GatePrep Plus end automatically after 14 days with zero obligation and "
        "no automatic NACH or card charge.",
    ),
    (
        "ind_hn_ar_044",
        "fam_fair_ar_upi_12",
        False,
        "fair_auto_renewal",
        "Users who cancel an annual Pixel Veda plan mid-term stop all future renewals immediately and "
        "receive a pro-rata refund for full remaining months within 5 working days.",
    ),
    (
        "ind_hn_ar_045",
        "fam_fair_ar_upi_13",
        True,
        "fair_auto_renewal",
        "Healthians CarePass sends a 24-hour pre-debit SMS and email prior to annual renewal of Rs. 999 "
        "and honours one-click cancellation from both our app and your UPIPSP mandate manager.",
    ),

    # =========================================================================
    # B. FAIR DEPOSIT CONTRAST PAIRS (>= 30 clauses; here 35 clauses)
    # =========================================================================
    (
        "ind_hn_hd_001",
        "fam_hd_lease_chn_paint",
        True,
        "fair_deposit",
        "The interest-free security deposit of Rs. 1,00,000 for the Velachery flat shall be refunded in "
        "full via NEFT within 7 days of key handover, with zero deduction for routine painting or fair "
        "wear and tear under the TNRRRLT Act.",
    ),
    (
        "ind_hn_hd_002",
        "fam_hd_lease_blr_month",
        True,
        "fair_deposit",
        "Upon vacating the Whitefield apartment, the Lessor shall return the entire security deposit "
        "within 10 banking days, deducting only documented, receipt-backed actual structural damage and "
        "no flat one-month painting charge.",
    ),
    (
        "ind_hn_hd_003",
        "fam_hd_lease_mum_lock",
        True,
        "fair_deposit",
        "If the Licensee vacates after serving 30 days' written notice, the INR 1,80,000 security "
        "deposit is refunded simultaneously with possession handover without any early-exit forfeiture.",
    ),
    (
        "ind_hn_hd_004",
        "fam_hd_lease_del_pg",
        True,
        "fair_deposit",
        "MetroNest PG refunds 100% of the Rs. 30,000 refundable security deposit via UPI within 5 "
        "working days of check-out, minus unpaid electricity bills based on sub-meter readings only.",
    ),
    (
        "ind_hn_hd_005",
        "fam_hd_coaching_fee",
        False,
        "fair_deposit",
        "Students withdrawing from ShikshaShastra before batch start or within 15 days of orientation "
        "receive a full refund of the Rs. 25,000 caution deposit and pro-rata tuition within 10 days.",
    ),
    (
        "ind_hn_hd_006",
        "fam_hd_lease_hyd_wear",
        True,
        "fair_deposit",
        "Normal ageing of paint, fixtures, and flooring in the Gachibowli flat constitutes fair wear "
        "and tear and shall not be deducted from the Tenant's security deposit.",
    ),
    (
        "ind_hn_hd_007",
        "fam_hd_lease_pune_ded",
        True,
        "fair_deposit",
        "The Licensor in Baner shall refund the INR 1,00,000 deposit within 7 days of joint inspection; "
        "any repair deduction requires mutual sign-off and actual vendor GST invoices, never a flat "
        "percentage.",
    ),
    (
        "ind_hn_hd_008",
        "fam_hd_wedding_adv",
        False,
        "fair_deposit",
        "Cancellations notified at least 60 days prior to the event receive a refund of the booking "
        "deposit within 14 days after deducting only documented third-party permit costs actually "
        "incurred.",
    ),
    (
        "ind_hn_hd_009",
        "fam_hd_hospital_dep",
        True,
        "fair_deposit",
        "If a scheduled admission is cancelled prior to procedure start, 100% of the Rs. 50,000 inpatient "
        "deposit is refunded to the patient's bank account within 48 hours without administrative "
        "deductions.",
    ),
    (
        "ind_hn_hd_010",
        "fam_hd_car_booking",
        True,
        "fair_deposit",
        "Vehicle booking advances of INR 21,000 at MetroWheels are fully refundable within 7 working "
        "days upon customer cancellation prior to RTO invoicing, with zero cancellation penalty.",
    ),
    (
        "ind_hn_hd_011",
        "fam_hd_school_caution",
        False,
        "fair_deposit",
        "The INR 35,000 school caution deposit is refunded in full within 15 days of issuing the "
        "Transfer Certificate, subject only to return of borrowed library books.",
    ),
    (
        "ind_hn_hd_012",
        "fam_hd_cowork_sec",
        True,
        "fair_deposit",
        "DeskHive refunds your entire two-month security deposit via RTGS within 10 business days of "
        "vacating, with no cabin-repainting or IT de-provisioning deductions.",
    ),
    (
        "ind_hn_hd_013",
        "fam_hd_furn_deposit",
        True,
        "fair_deposit",
        "Appliance security deposits of INR 10,000 are refunded 100% within 72 hours of pickup; ordinary "
        "surface scuffs and normal domestic wear are never charged to the subscriber.",
    ),
    (
        "ind_hn_hd_014",
        "fam_hd_isp_router_dep",
        True,
        "fair_deposit",
        "Returning the FiberMax ONT router in working order entitles the subscriber to a 100% refund of "
        "the Rs. 1,500 equipment deposit within 7 days without restocking fees.",
    ),
    (
        "ind_hn_hd_015",
        "fam_hd_builder_token",
        True,
        "fair_deposit",
        "Expression-of-interest deposits of INR 1,00,000 are fully refundable without forfeiture within "
        "10 days if the homebuyer chooses not to execute the allotment agreement.",
    ),
    (
        "ind_hn_hd_016",
        "fam_hd_ev_battery_dep",
        True,
        "fair_deposit",
        "Your Rs. 15,000 battery security deposit is refunded in full within 5 working days of scooter "
        "return, with no recalibration or battery-ageing deduction.",
    ),
    (
        "ind_hn_hd_017",
        "fam_hd_lease_chn_ac",
        True,
        "fair_deposit",
        "In this Mylapore tenancy governed by the TNRRRLT Act, security deposit capped at three months' "
        "rent is returned on the day of vacant possession minus only itemized arrears and proven damage.",
    ),
    (
        "ind_hn_hd_018",
        "fam_hd_hostel_mess",
        True,
        "fair_deposit",
        "Kaveri Hostel refunds the Rs. 15,000 student caution deposit within 14 days of graduation "
        "after adjusting only verified mess dues, with zero room-whitewashing deduction.",
    ),
    (
        "ind_hn_hd_019",
        "fam_hd_lease_kol_ded",
        True,
        "fair_deposit",
        "At lease expiry in Salt Lake, the Landlord shall refund the full security deposit of Rs. 52,000 "
        "within 7 days; no flat one-month restoration levy shall apply.",
    ),
    (
        "ind_hn_hd_020",
        "fam_hd_interior_token",
        False,
        "fair_deposit",
        "If the final BOQ exceeds the initial estimate by more than 10%, the homeowner may cancel and "
        "receive a full refund of the INR 50,000 booking deposit minus only delivered 3D CAD drawings.",
    ),
    (
        "ind_hn_hd_021",
        "fam_fair_hd_01",
        False,
        "fair_deposit",
        "Consistent with Section 74 of the Indian Contract Act, any deduction from the Rs. 80,000 "
        "security deposit is strictly limited to reasonable, receipt-supported actual loss caused by "
        "tenant breach.",
    ),
    (
        "ind_hn_hd_022",
        "fam_fair_hd_02",
        True,
        "fair_deposit",
        "Delayed return of the security deposit beyond 7 days of key handover obligates the Landlord to "
        "pay simple interest at 8% per annum until full settlement, with no arbitrary holdbacks.",
    ),
    (
        "ind_hn_hd_023",
        "fam_fair_hd_03",
        True,
        "fair_deposit",
        "No non-refundable move-in, painting, acid-cleaning, or pest-control surcharge shall be deducted "
        "from the Lessee's INR 1,20,000 refundable deposit in Indiranagar.",
    ),
    (
        "ind_hn_hd_024",
        "fam_fair_hd_04",
        False,
        "fair_deposit",
        "Both parties shall sign a photographed move-in and move-out checklist, and the deposit of Rs. "
        "90,000 shall be refunded via IMPS within 5 days minus only mutually verified breakage.",
    ),
    (
        "ind_hn_hd_025",
        "fam_fair_hd_05",
        True,
        "fair_deposit",
        "If the Tenant terminates the Gurugram lease during the lock-in due to employer relocation with "
        "60 days' notice, the security deposit is refunded in full without forfeiture.",
    ),
    (
        "ind_hn_hd_026",
        "fam_fair_hd_06",
        False,
        "fair_deposit",
        "Gas-cylinder and smart-meter security deposits of Rs. 3,500 are refunded 100% to the consumer's "
        "linked bank account within 7 working days of connection surrender.",
    ),
    (
        "ind_hn_hd_027",
        "fam_fair_hd_07",
        True,
        "fair_deposit",
        "SaaS implementation advances of INR 30,000 are held as refundable milestones and returned in "
        "full within 10 days if onboarding is not completed by the agreed go-live date.",
    ),
    (
        "ind_hn_hd_028",
        "fam_fair_hd_08",
        False,
        "fair_deposit",
        "Club locker caution money of Rs. 2,500 is refunded immediately at the reception desk upon key "
        "return at any time after membership completion.",
    ),
    (
        "ind_hn_hd_029",
        "fam_fair_hd_09",
        True,
        "fair_deposit",
        "Repainting the Besant Nagar apartment between tenancies is the Landlord's sole expense and "
        "shall never be recovered from the outgoing Tenant's security deposit.",
    ),
    (
        "ind_hn_hd_030",
        "fam_fair_hd_10",
        False,
        "fair_deposit",
        "Any proposed deduction from the INR 60,000 security deposit must be communicated with itemized "
        "repair bills within 5 days of vacating, and the undisputed balance is transferred immediately.",
    ),
    (
        "ind_hn_hd_031",
        "fam_fair_hd_11",
        True,
        "fair_deposit",
        "Catering advances of Rs. 40,000 are refundable within 7 days upon postponement notified 15 days "
        "ahead, minus only non-recoverable perishable purchases supported by vendor invoices.",
    ),
    (
        "ind_hn_hd_032",
        "fam_fair_hd_12",
        True,
        "fair_deposit",
        "Diagnostic equipment rental deposits of Rs. 12,000 carry zero depreciation or sanitization "
        "deduction and are refunded in full within 3 banking days of pickup.",
    ),
    (
        "ind_hn_hd_033",
        "fam_fair_hd_13",
        False,
        "fair_deposit",
        "In Powai residential licenses, 100% of the security deposit is held in escrow and released to "
        "the Licensee on handover day subject only to cleared society utility bills.",
    ),
    (
        "ind_hn_hd_034",
        "fam_fair_hd_14",
        True,
        "fair_deposit",
        "Coaching hostel security deposits of INR 10,000 are completely refundable within 10 days of "
        "vacating, with no mandatory mattress or room-refurbishment cut.",
    ),
    (
        "ind_hn_hd_035",
        "fam_fair_hd_15",
        True,
        "fair_deposit",
        "Minor nail holes and natural sun-fading of walls are excluded as normal wear and tear and "
        "cannot reduce the refund of your Rs. 75,000 tenancy deposit.",
    ),

    # =========================================================================
    # C. FAIR ARBITRATION / DISPUTE CONTRAST PAIRS (>= 30 clauses; here 35)
    # =========================================================================
    (
        "ind_hn_fa_001",
        "fam_fa_nbfc_sole",
        True,
        "fair_arbitration",
        "Disputes may be referred by mutual consent to an independent arbitrator jointly selected from "
        "the Mumbai Centre for International Arbitration panel, without restricting the borrower's right "
        "to approach the RBI Ombudsman or Consumer Commissions.",
    ),
    (
        "ind_hn_fa_002",
        "fam_fa_lease_chn_arb",
        True,
        "fair_arbitration",
        "Nothing in this Adyar tenancy agreement restricts either party's statutory access to the Rent "
        "Authority and Rent Court constituted under the Tamil Nadu Regulation of Rights and "
        "Responsibilities of Landlords and Tenants Act, 2017.",
    ),
    (
        "ind_hn_fa_003",
        "fam_fa_edtech_seat",
        True,
        "fair_arbitration",
        "Students retain full statutory rights to file grievances on e-Daakhil before the District "
        "Consumer Disputes Redressal Commission where they reside; optional arbitration requires mutual "
        "appointment of a neutral arbitrator.",
    ),
    (
        "ind_hn_fa_004",
        "fam_fa_builder_rera",
        True,
        "fair_arbitration",
        "This arbitration clause is strictly subject to and does not waive the Allottee's statutory "
        "remedies before the State RERA Authority or Consumer Commissions under the Consumer Protection "
        "Act, 2019.",
    ),
    (
        "ind_hn_fa_005",
        "fam_fa_ecom_waiver",
        True,
        "fair_arbitration",
        "Customers may pursue defective-product claims before their local District Consumer Commission "
        "or opt voluntarily for online mediation; ShopKart never unilaterally appoints an arbitrator.",
    ),
    (
        "ind_hn_fa_006",
        "fam_fa_hospital_arb",
        True,
        "fair_arbitration",
        "Any billing disagreement not resolved by the Grievance Desk may be taken before competent "
        "Consumer Commissions or civil courts, or to a mutually agreed independent arbitrator.",
    ),
    (
        "ind_hn_fa_007",
        "fam_fa_telecom_arb",
        True,
        "fair_arbitration",
        "Subscribers may escalate unresolved billing complaints to the Appellate Authority or District "
        "Consumer Commission; neither party has unilateral authority to nominate a sole arbitrator.",
    ),
    (
        "ind_hn_fa_008",
        "fam_fa_gym_arb",
        True,
        "fair_arbitration",
        "Membership disputes may be filed before the local Consumer Commission at the member's option, "
        "or referred by mutual written agreement to a neutral arbitrator under the 1996 Act.",
    ),
    (
        "ind_hn_fa_009",
        "fam_fa_used_car",
        False,
        "fair_arbitration",
        "If arbitration is elected by both buyer and AutoBazaar in writing, a single neutral arbitrator "
        "shall be jointly appointed in accordance with Section 12(5) of the Arbitration and Conciliation "
        "Act, 1996, while preserving Consumer Commission remedies.",
    ),
    (
        "ind_hn_fa_010",
        "fam_fa_pg_hostel_arb",
        True,
        "fair_arbitration",
        "Residents of NestStay retain unhindered access to local Rent Authorities and Consumer Forums, "
        "and no employee or nominee of NestStay may serve as arbitrator.",
    ),
    (
        "ind_hn_fa_011",
        "fam_fa_wallet_arb",
        True,
        "fair_arbitration",
        "Users may escalate unauthorized UPI debit complaints to the RBI Integrated Ombudsman or "
        "District Consumer Commission at zero fee; arbitration is entirely voluntary and mutually "
        "appointed.",
    ),
    (
        "ind_hn_fa_012",
        "fam_fa_insure_arb",
        True,
        "fair_arbitration",
        "Policyholders retain full rights to approach the Insurance Ombudsman and Consumer Commissions; "
        "quantum-only arbitration uses an independent arbitrator jointly nominated by both sides.",
    ),
    (
        "ind_hn_fa_013",
        "fam_fa_wedding_venue",
        False,
        "fair_arbitration",
        "Any venue dispute may be brought before the competent Consumer Commission or referred to an "
        "independent arbitrator jointly selected by the client and venue, with arbitral fees shared "
        "equally.",
    ),
    (
        "ind_hn_fa_014",
        "fam_fa_packers_arb",
        True,
        "fair_arbitration",
        "Customers may file transit-damage complaints in the Consumer Commission at either the origin "
        "or destination city; BharatShift claims no unilateral right to pick an arbitrator.",
    ),
    (
        "ind_hn_fa_015",
        "fam_fa_solar_rooftop",
        True,
        "fair_arbitration",
        "In compliance with Section 12(5) read with the Seventh Schedule of the Arbitration Act, no "
        "director, employee, or advisor of SuryaGrid is eligible to act as or appoint a sole arbitrator.",
    ),
    (
        "ind_hn_fa_016",
        "fam_fa_broker_wealth",
        False,
        "fair_arbitration",
        "Client grievances may be resolved through SEBI SCORES, neutral stock-exchange institutional "
        "panels with joint arbitrator choice, or statutory Consumer Commissions.",
    ),
    (
        "ind_hn_fa_017",
        "fam_fa_interior_firm",
        True,
        "fair_arbitration",
        "Homeowners preserve full rights under the Consumer Protection Act, 2019; if both parties agree "
        "to arbitrate, a neutral architect-arbitrator shall be appointed by mutual consent.",
    ),
    (
        "ind_hn_fa_018",
        "fam_fa_travel_pkg",
        True,
        "fair_arbitration",
        "Travellers can file e-Daakhil claims from their home district without restriction, and optional "
        "arbitration proceeds only before a jointly nominated independent arbitrator.",
    ),
    (
        "ind_hn_fa_019",
        "fam_fa_appliance_amc",
        True,
        "fair_arbitration",
        "Nothing in this AMC contract curtails your statutory right to seek redress before the District "
        "Consumer Disputes Redressal Commission.",
    ),
    (
        "ind_hn_fa_020",
        "fam_fa_cowork_arb",
        False,
        "fair_arbitration",
        "If commercial mediation fails, the parties shall jointly appoint an independent sole arbitrator "
        "from the Delhi International Arbitration Centre panel, or approach the High Court under Section "
        "11.",
    ),
    (
        "ind_hn_fa_021",
        "fam_fa_coaching_kota",
        True,
        "fair_arbitration",
        "Students and parents retain unimpaired access to Consumer Commissions in their home city; no "
        "unilateral Kota arbitration clause applies.",
    ),
    (
        "ind_hn_fa_022",
        "fam_fa_ev_lease_arb",
        True,
        "fair_arbitration",
        "Consumer disputes under this EV subscription may be brought before statutory Consumer Forums, "
        "or by mutual election before a neutral arbitrator jointly appointed at the subscriber's city.",
    ),
    (
        "ind_hn_fa_023",
        "fam_fa_furniture_rent",
        True,
        "fair_arbitration",
        "CasaRent never appoints a company-affiliated arbitrator; unresolved disputes may go to the "
        "District Consumer Commission or a mutually agreed neutral mediator.",
    ),
    (
        "ind_hn_fa_024",
        "fam_fair_fa_01",
        False,
        "fair_arbitration",
        "Where both parties consent in writing after a dispute arises, arbitration shall be conducted by "
        "a mutually appointed neutral arbitrator seated in the consumer's state of residence, while "
        "preserving all Consumer Protection Act remedies.",
    ),
    (
        "ind_hn_fa_025",
        "fam_fair_fa_02",
        True,
        "fair_arbitration",
        "Neither the Company nor the Landlord shall have unilateral authority to nominate a sole "
        "arbitrator; failing mutual agreement within 30 days, appointment lies with the competent Court "
        "under Section 11.",
    ),
    (
        "ind_hn_fa_026",
        "fam_fair_fa_03",
        True,
        "fair_arbitration",
        "This dispute resolution clause is non-exclusive for consumers and does not bar complaints "
        "before the District, State, or National Consumer Disputes Redressal Commission.",
    ),
    (
        "ind_hn_fa_027",
        "fam_fair_fa_04",
        False,
        "fair_arbitration",
        "For claims below INR 5,00,000, the Company bears 100% of institutional filing fees if the "
        "consumer voluntarily elects neutral ODR arbitration with a jointly selected arbitrator.",
    ),
    (
        "ind_hn_fa_028",
        "fam_fair_fa_05",
        True,
        "fair_arbitration",
        "All tenancy disputes in Chennai remain subject to the statutory jurisdiction of the Rent "
        "Authority and Rent Court under Sections 34 and 40 of the TNRRRLT Act, 2017, with no forced "
        "private arbitration.",
    ),
    (
        "ind_hn_fa_029",
        "fam_fair_fa_06",
        False,
        "fair_arbitration",
        "Any arbitrator appointed by mutual consent of the parties must furnish a mandatory impartiality "
        "disclosure under Section 12 of the Arbitration and Conciliation Act, 1996.",
    ),
    (
        "ind_hn_fa_030",
        "fam_fair_fa_07",
        True,
        "fair_arbitration",
        "Consumers are never required to travel outside their home district or waive statutory consumer "
        "forum jurisdiction to resolve billing or warranty claims.",
    ),
    (
        "ind_hn_fa_031",
        "fam_fair_fa_08",
        False,
        "fair_arbitration",
        "Optional conciliation through the government Online Dispute Resolution portal is available free "
        "of charge, leaving your right to approach Consumer Commissions fully intact.",
    ),
    (
        "ind_hn_fa_032",
        "fam_fair_fa_09",
        True,
        "fair_arbitration",
        "No officer, legal counsel, shareholder, or vendor of the Lender may act as or designate an "
        "arbitrator in any dispute with the borrower.",
    ),
    (
        "ind_hn_fa_033",
        "fam_fair_fa_10",
        False,
        "fair_arbitration",
        "Should both parties mutually elect institutional arbitration under IAMC Hyderabad rules, a "
        "neutral sole arbitrator shall be appointed from the independent roster without affecting "
        "consumer-court rights.",
    ),
    (
        "ind_hn_fa_034",
        "fam_fair_fa_11",
        True,
        "fair_arbitration",
        "Nothing in these Terms compels private arbitration or prevents a consumer from filing an e-"
        "Daakhil petition under the Consumer Protection Act, 2019.",
    ),
    (
        "ind_hn_fa_035",
        "fam_fair_fa_12",
        False,
        "fair_arbitration",
        "Courts and statutory Consumer Commissions at the customer's place of residence shall have "
        "concurrent jurisdiction over all disputes under this agreement.",
    ),

    # =========================================================================
    # D. EXPLICIT NEGATED SAFE CLAUSES (DPDP data privacy + multi-keyword safe)
    # =========================================================================
    (
        "ind_hn_ds_001",
        "fam_ds_upi_lender",
        True,
        "negated_data_selling",
        "PaisaBridge does not sell, rent, trade, license, or broker your UPI transaction history, KYC "
        "records, or SMS metadata to third-party advertisers, NBFC lead buyers, or data brokers.",
    ),
    (
        "ind_hn_ds_002",
        "fam_ds_health_wear",
        True,
        "negated_data_selling",
        "ArogyaBand never sells or commercially shares your heart-rate logs, sleep metrics, or health "
        "records with insurance underwriters, pharma marketers, or ad networks.",
    ),
    (
        "ind_hn_ds_003",
        "fam_ds_edtech_leads",
        True,
        "negated_data_selling",
        "RankLeap does not sell or rent student phone numbers, test scores, or parent details to "
        "colleges, loan agents, or commercial telemarketing call centers.",
    ),
    (
        "ind_hn_ds_004",
        "fam_ds_realty_portal",
        True,
        "negated_data_selling",
        "Griha Khoj never sells or brokers your mobile number, KYC documents, or home-search history "
        "to external mortgage marketers or third-party lead aggregators.",
    ),
    (
        "ind_hn_ds_005",
        "fam_ds_superapp_loc",
        True,
        "negated_data_selling",
        "BazaarOne collects delivery GPS solely while an order is in transit and never sells location "
        "traces or purchase histories to ad exchanges or retail data brokers.",
    ),
    (
        "ind_hn_ds_006",
        "fam_ds_job_board",
        True,
        "negated_data_selling",
        "NaukriSetu shares your resume only with employers you explicitly apply to and never sells "
        "candidate CVs, salary details, or contact numbers to credit-card telecallers or lead buyers.",
    ),
    (
        "ind_hn_ds_007",
        "fam_ds_matrimony_data",
        True,
        "negated_data_selling",
        "VivahSutra does not rent, trade, or monetize member photographs, family contact lists, or "
        "profile disclosures with wedding financiers or commercial sponsors.",
    ),
    (
        "ind_hn_ds_008",
        "fam_ds_astro_data",
        True,
        "negated_data_selling",
        "GrahaVaani keeps birth charts and consultation audio strictly confidential and never sells "
        "user data to behavioural advertising platforms.",
    ),
    (
        "ind_hn_ds_009",
        "fam_ds_travel_ota",
        True,
        "negated_data_selling",
        "YatraMitra transmits PNR details solely to airlines and IRCTC to issue tickets and never sells "
        "passenger travel histories to timeshare marketers or data brokers.",
    ),
    (
        "ind_hn_ds_010",
        "fam_ds_fastag_fleet",
        True,
        "negated_data_selling",
        "HighwayPay does not sell or share vehicle RC details, toll timestamps, or owner phone numbers "
        "with motor-insurance telemarketers or auto dealerships.",
    ),
    (
        "ind_hn_ds_011",
        "fam_ds_loyalty_scan",
        True,
        "negated_data_selling",
        "ReceiptReward never reads private emails and never sells itemized purchase data to hedge funds, "
        "ad networks, or commercial data brokers.",
    ),
    (
        "ind_hn_ds_012",
        "fam_ds_clinic_portal",
        True,
        "negated_data_selling",
        "MedSlot India strictly prohibits selling or licensing patient appointment records, diagnostic "
        "categories, or phone numbers to nutraceutical brands or third-party marketers.",
    ),
    (
        "ind_hn_ds_013",
        "fam_ds_wifi_captive",
        True,
        "negated_data_selling",
        "MetroFree Wi-Fi logs OTP timestamps solely for statutory CERT-In compliance and never sells "
        "browsed domains or mobile numbers to advertising exchanges.",
    ),
    (
        "ind_hn_ds_014",
        "fam_ds_parenting_app",
        True,
        "negated_data_selling",
        "ShishuCare never rents or sells parent contact details or child vaccination schedules to "
        "formula brands, cord-blood marketers, or preschool chains.",
    ),
    (
        "ind_hn_ds_015",
        "fam_ds_tax_leads",
        True,
        "negated_data_selling",
        "KarMitra processes your Form-16 solely to prepare your tax return and never sells or licenses "
        "income or PAN data to ULIP sellers, wealth brokers, or loan marketers.",
    ),
    (
        "ind_hn_ds_016",
        "fam_ds_calling_id",
        True,
        "negated_data_selling",
        "CallerKavach never uploads your phonebook without explicit opt-in and never sells contact "
        "directories to B2C lead-enrichment vendors.",
    ),
    (
        "ind_hn_ds_017",
        "fam_ds_bnpl_checkout",
        True,
        "negated_data_selling",
        "SplitPe shares repayment status only with RBI-licensed credit bureaus as required by law and "
        "never sells cart items or user profiles to affiliate marketers.",
    ),
    (
        "ind_hn_ds_018",
        "fam_ds_coupon_ext",
        True,
        "negated_data_selling",
        "BachatBuddy checks coupon codes locally on supported checkout pages and never sells browsing "
        "histories or clickstreams to market-intelligence brokers.",
    ),
    (
        "ind_hn_ds_019",
        "fam_ds_ev_telematics",
        True,
        "negated_data_selling",
        "VoltRide uses battery telemetry solely for diagnostics and never sells rider GPS routes to "
        "outdoor advertisers, insurers, or location-data brokers.",
    ),
    (
        "ind_hn_ds_020",
        "fam_ds_gaming_sdk",
        True,
        "negated_data_selling",
        "We do not sell, rent, or broker device IDs, geolocation, or wallet histories to external gaming "
        "affiliates or third-party ad networks.",
    ),
    (
        "ind_hn_ds_021",
        "fam_neg_dpdp_01",
        True,
        "negated_data_selling",
        "Under Section 6 of the Digital Personal Data Protection Act, 2023, we never bundle core "
        "service access with consent for third-party marketing or data monetization.",
    ),
    (
        "ind_hn_ds_022",
        "fam_neg_dpdp_02",
        True,
        "negated_data_selling",
        "Upon consent withdrawal under Section 12 of the DPDP Act, we erase your personal records within "
        "72 hours and never retain copies for third-party commercial resale.",
    ),
    (
        "ind_hn_ds_023",
        "fam_neg_dpdp_03",
        True,
        "negated_data_selling",
        "We have zero data-brokering partnerships and do not sell, trade, or monetize customer Aadhaar "
        "masking tokens, PAN numbers, or bank account details.",
    ),
    (
        "ind_hn_ds_024",
        "fam_neg_dpdp_04",
        True,
        "negated_data_selling",
        "Core app functionality works in full even if you decline optional analytics; we never sell "
        "behavioural telemetry to third-party advertising networks.",
    ),
    (
        "ind_hn_ds_025",
        "fam_neg_dpdp_05",
        True,
        "negated_data_selling",
        "Our payment gateway processors act strictly under confidentiality instructions to settle your "
        "UPI transaction and are contractually barred from selling or marketing with your data.",
    ),
    (
        "ind_hn_ds_026",
        "fam_neg_dpdp_06",
        True,
        "negated_data_selling",
        "We neither sell nor rent tenant KYC submissions or lease copies to real-estate brokers, "
        "packers-and-movers, or home-loan telecallers.",
    ),
    (
        "ind_hn_ds_027",
        "fam_neg_dpdp_07",
        True,
        "negated_data_selling",
        "Your contact list remains on your handset; we do not upload, harvest, or sell address-book "
        "entries to any third-party marketing partner.",
    ),
    (
        "ind_hn_ds_028",
        "fam_neg_dpdp_08",
        True,
        "negated_data_selling",
        "No personal information collected during clinic registration is ever sold, licensed, or traded "
        "to pharmaceutical reps, wellness advertisers, or data aggregators.",
    ),
    (
        "ind_hn_ds_029",
        "fam_neg_dpdp_09",
        True,
        "negated_data_selling",
        "We do not monetize student classroom recordings, attendance logs, or parent phone numbers "
        "through third-party lead-generation brokers.",
    ),
    (
        "ind_hn_ds_030",
        "fam_neg_dpdp_10",
        True,
        "negated_data_selling",
        "Zero customer records are shared with external ad-tech exchanges; you may export or permanently "
        "delete your account data anytime from Privacy Settings.",
    ),
    (
        "ind_hn_ds_031",
        "fam_neg_dpdp_11",
        True,
        "negated_data_selling",
        "We do not sell, lease, rent, or barter your GSTIN invoices or business ledger entries to NBFC "
        "cold-callers or commercial credit brokers.",
    ),
    (
        "ind_hn_ds_032",
        "fam_neg_dpdp_12",
        True,
        "negated_data_selling",
        "Voice queries processed by our Hindi assistant are never sold or licensed to third-party "
        "advertising platforms or external data resellers.",
    ),
    (
        "ind_hn_ds_033",
        "fam_neg_dpdp_13",
        True,
        "negated_data_selling",
        "Without your separate, specific opt-in consent, we never disclose your email or mobile number "
        "to co-branded sponsors or marketing affiliates.",
    ),
    (
        "ind_hn_ds_034",
        "fam_neg_dpdp_14",
        True,
        "negated_data_selling",
        "Smart-watch step counts and SpO2 readings are encrypted for your personal view and are never "
        "sold to health insurers or commercial brokers.",
    ),
    (
        "ind_hn_ds_035",
        "fam_neg_dpdp_15",
        True,
        "negated_data_selling",
        "We do not sell or trade subscriber watch histories, search logs, or demographic profiles to "
        "third-party advertisers or political campaigners.",
    ),
    (
        "ind_hn_ds_036",
        "fam_neg_multi_01",
        True,
        "negated_multi_safe",
        "This agreement has no UPI AutoPay auto-renewal, deducts no non-refundable painting fee from "
        "your INR 50,000 security deposit, never sells your data to third-party brokers, and preserves "
        "Consumer Commission jurisdiction.",
    ),
    (
        "ind_hn_ds_037",
        "fam_neg_multi_02",
        True,
        "negated_multi_safe",
        "We do not charge recurring e-NACH debits without 24-hour prior notice, do not forfeit security "
        "deposits for normal wear and tear, and never appoint a unilateral sole arbitrator.",
    ),
    (
        "ind_hn_ds_038",
        "fam_neg_multi_03",
        True,
        "negated_multi_safe",
        "Your 14-day trial carries no automatic billing, your KYC data is never sold to advertisers, "
        "and all disputes remain open before District Consumer Commissions.",
    ),
    (
        "ind_hn_ds_039",
        "fam_neg_multi_04",
        True,
        "negated_multi_safe",
        "Neither party waives TNRRRLT Rent Court jurisdiction, no flat repainting sum is withheld from "
        "the Rs. 90,000 advance deposit, and tenant phone numbers are never shared with brokers.",
    ),
    (
        "ind_hn_ds_040",
        "fam_neg_multi_05",
        True,
        "negated_multi_safe",
        "Cancel your Rs. 499 plan online in one click with zero penalty; we never auto-debit without a "
        "24-hour RBI alert and never sell personal data to third parties.",
    ),
    (
        "ind_hn_ds_041",
        "fam_neg_multi_06",
        True,
        "negated_data_selling",
        "We never sell, rent, trade, or monetize customer prescription uploads or diagnostic PDFs with "
        "external marketers, insurers, or data brokers.",
    ),
    (
        "ind_hn_ds_042",
        "fam_neg_multi_07",
        True,
        "negated_data_selling",
        "Mutual-fund portfolio holdings imported via Account Aggregator are read-only, revocable in one "
        "click, and never sold to wealth telemarketers or third-party brokers.",
    ),
    (
        "ind_hn_ds_043",
        "fam_neg_multi_08",
        True,
        "negated_data_selling",
        "Electricity-bill consumer numbers linked for reminders are never sold or licensed to solar "
        "vendors, appliance marketers, or data resellers.",
    ),
    (
        "ind_hn_ds_044",
        "fam_neg_multi_09",
        True,
        "negated_data_selling",
        "Society gate-entry logs on DwarPal are deleted every 30 days and are never sold to e-commerce "
        "advertisers, local brokers, or marketing agencies.",
    ),
    (
        "ind_hn_ds_045",
        "fam_neg_multi_10",
        True,
        "negated_data_selling",
        "Wedding guest lists uploaded for digital RSVP invitations are never sold, rented, or shared "
        "with jewellery brands, travel agents, or lead brokers.",
    ),
    (
        "ind_hn_ds_046",
        "fam_neg_multi_11",
        True,
        "negated_auto_renewal",
        "No recurring debit is ever initiated on your saved RuPay card or UPI AutoPay handle after a "
        "free trial unless you explicitly opt in and receive our 24-hour pre-debit SMS.",
    ),
    (
        "ind_hn_ds_047",
        "fam_neg_multi_12",
        True,
        "negated_auto_renewal",
        "We do not lock subscribers into annual rollovers or require phone calls or registered letters "
        "to cancel online subscriptions.",
    ),
    (
        "ind_hn_ds_048",
        "fam_neg_multi_13",
        True,
        "negated_auto_renewal",
        "Pausing or cancelling your INR 299 monthly pack takes two taps in the app, with zero notice-"
        "period trap and no silent renewal charges.",
    ),
    (
        "ind_hn_ds_049",
        "fam_neg_multi_14",
        True,
        "negated_deposit",
        "No part of the INR 60,000 refundable tenancy deposit is designated non-refundable, and no "
        "deduction may be made without joint inspection and actual repair receipts.",
    ),
    (
        "ind_hn_ds_050",
        "fam_neg_multi_15",
        True,
        "negated_deposit",
        "We never forfeit customer booking deposits or charge flat cleaning/whitewashing penalties that "
        "exceed proven loss under Section 74 of the Indian Contract Act.",
    ),
    (
        "ind_hn_ds_051",
        "fam_neg_multi_16",
        True,
        "negated_deposit",
        "Zero caution money is withheld when a student withdraws before classes begin; the full Rs. "
        "20,000 deposit returns via NEFT within 7 working days.",
    ),
    (
        "ind_hn_ds_052",
        "fam_neg_multi_17",
        True,
        "negated_arbitration",
        "We do not impose mandatory company-appointed sole arbitration and never ask consumers to waive "
        "their right to approach District or State Consumer Commissions.",
    ),
    (
        "ind_hn_ds_053",
        "fam_neg_multi_18",
        True,
        "negated_arbitration",
        "No unilateral appointment of an interested arbitrator is permitted under this contract; "
        "statutory Rent Court and Consumer Forum remedies remain unaffected.",
    ),
    (
        "ind_hn_ds_054",
        "fam_neg_multi_19",
        True,
        "negated_arbitration",
        "Arbitration is never compulsory for retail customers, and neither party may appoint its own "
        "employee, counsel, or director as sole arbitrator.",
    ),
    (
        "ind_hn_ds_055",
        "fam_neg_multi_20",
        True,
        "negated_data_selling",
        "We do not sell, rent, license, or disclose customer KYC records, UPI IDs, or call logs to "
        "any third-party data broker or ad network.",
    ),
    (
        "ind_hn_ds_056",
        "fam_neg_multi_21",
        True,
        "negated_data_selling",
        "Food-delivery order histories and dietary preferences on SwadBox are never sold to insurance "
        "companies, pharma advertisers, or external marketing brokers.",
    ),
    (
        "ind_hn_ds_057",
        "fam_neg_multi_22",
        True,
        "negated_data_selling",
        "Cab-hailing pickup and drop addresses are used strictly to dispatch your driver and are never "
        "sold to real-estate marketers or location-intelligence brokers.",
    ),
    (
        "ind_hn_ds_058",
        "fam_neg_multi_23",
        True,
        "negated_data_selling",
        "Broadband DNS queries on SwiftFiber are never logged for behavioural profiling or sold to "
        "third-party ad-targeting exchanges.",
    ),
    (
        "ind_hn_ds_059",
        "fam_neg_multi_24",
        True,
        "negated_data_selling",
        "Digital locker copies of driving licences and mark sheets are encrypted end-to-end and never "
        "sold or shared with background-verification resellers or marketers.",
    ),
    (
        "ind_hn_ds_060",
        "fam_neg_multi_25",
        True,
        "negated_data_selling",
        "Point-of-sale billing mobile numbers collected for digital receipts are never enrolled in "
        "marketing lists or sold to third-party retail brokers.",
    ),
    (
        "ind_hn_ds_061",
        "fam_neg_multi_26",
        True,
        "negated_auto_renewal",
        "Enabling autopay is never mandatory to purchase a monthly plan, and active UPI mandates always "
        "carry a 24-hour pre-debit alert and instant in-app cancellation.",
    ),
    (
        "ind_hn_ds_062",
        "fam_neg_multi_27",
        True,
        "negated_auto_renewal",
        "Trial users are never charged automatically when the 7-day preview expires; paid subscriptions "
        "start only if you manually complete checkout afterward.",
    ),
    (
        "ind_hn_ds_063",
        "fam_neg_multi_28",
        True,
        "negated_deposit",
        "Landlords on GrihaSafe Standard Leases cannot deduct non-refundable brokerage, painting, or "
        "deep-cleaning levies from the Tenant's refundable security deposit.",
    ),
    (
        "ind_hn_ds_064",
        "fam_neg_multi_29",
        True,
        "negated_deposit",
        "Equipment caution deposits of INR 5,000 are never forfeited for minor cosmetic scratches and "
        "are refunded in full within 5 working days.",
    ),
    (
        "ind_hn_ds_065",
        "fam_neg_multi_30",
        True,
        "negated_arbitration",
        "Consumers never forfeit access to e-Daakhil or local Consumer Commissions, and any optional "
        "arbitrator must be mutually appointed by both parties.",
    ),
    (
        "ind_hn_ds_066",
        "fam_neg_multi_31",
        True,
        "negated_data_selling",
        "Smart-TV viewing habits are never linked to your household mobile number or sold to ACR "
        "advertising brokers without explicit opt-in.",
    ),
    (
        "ind_hn_ds_067",
        "fam_neg_multi_32",
        True,
        "negated_data_selling",
        "Bookstore loyalty memberships never sell reader purchase lists, phone numbers, or addresses to "
        "mail-order catalogues or third-party marketers.",
    ),
    (
        "ind_hn_ds_068",
        "fam_neg_multi_33",
        True,
        "negated_data_selling",
        "Co-living Wi-Fi portals never monetize resident MAC addresses or browsing metadata with "
        "external advertising networks.",
    ),
    (
        "ind_hn_ds_069",
        "fam_neg_multi_34",
        True,
        "negated_data_selling",
        "Gold-savings app KYC details and nominee records are never sold or rented to jewellers, loan "
        "agents, or commercial lead brokers.",
    ),
    (
        "ind_hn_ds_070",
        "fam_neg_multi_35",
        True,
        "negated_data_selling",
        "Alumni directory contact details are restricted to verified batchmates and are never sold to "
        "credit-card issuers, insurers, or wealth telemarketers.",
    ),
    (
        "ind_hn_ds_071",
        "fam_neg_multi_36",
        True,
        "negated_auto_renewal",
        "Annual domain and hosting plans do not auto-debit your card unless auto-pay is switched on and "
        "confirmed after our 24-hour advance email and SMS alert.",
    ),
    (
        "ind_hn_ds_072",
        "fam_neg_multi_37",
        True,
        "negated_deposit",
        "Early termination due to medical emergency or job transfer with 30 days' notice never triggers "
        "forfeiture of your residential security deposit.",
    ),
    (
        "ind_hn_ds_073",
        "fam_neg_multi_38",
        True,
        "negated_arbitration",
        "Disputes under this consumer service contract are never locked into distant out-of-state "
        "arbitration before a company-nominated sole arbitrator.",
    ),
    (
        "ind_hn_ds_074",
        "fam_neg_multi_39",
        True,
        "negated_data_selling",
        "Telemedicine video consultations are never recorded for ad profiling or sold to pharmaceutical "
        "marketing agencies or data brokers.",
    ),
    (
        "ind_hn_ds_075",
        "fam_neg_multi_40",
        True,
        "negated_data_selling",
        "Pet-clinic vaccination records and owner phone numbers are never sold or traded to commercial "
        "pet-food marketers or insurance telecallers.",
    ),
    (
        "ind_hn_ds_076",
        "fam_neg_multi_41",
        True,
        "negated_auto_renewal",
        "No hidden subscription or recurring e-NACH charge is attached to single-item purchases on "
        "AyurStore India.",
    ),
    (
        "ind_hn_ds_077",
        "fam_neg_multi_42",
        True,
        "negated_deposit",
        "Banquet booking deposits are never forfeited when Force Majeure restrictions prevent the event; "
        "100% of the advance is refunded within 10 working days.",
    ),
    (
        "ind_hn_ds_078",
        "fam_neg_multi_43",
        True,
        "negated_arbitration",
        "This warranty never waives statutory Consumer Protection Act rights and never empowers the "
        "manufacturer to appoint a sole arbitrator unilaterally.",
    ),
    (
        "ind_hn_ds_079",
        "fam_neg_multi_44",
        True,
        "negated_data_selling",
        "School ERP parent apps never sell student photographs, bus GPS routes, or family phone numbers "
        "to edtech telemarketers or data brokers.",
    ),
    (
        "ind_hn_ds_080",
        "fam_neg_multi_45",
        True,
        "negated_data_selling",
        "Digital signature token applicants' Aadhaar e-KYC responses are never stored in plain text or "
        "sold to commercial lead aggregators.",
    ),
    (
        "ind_hn_ds_081",
        "fam_neg_multi_46",
        True,
        "negated_auto_renewal",
        "Newspaper digital trials never bill your UPI ID automatically at expiry; continuing requires "
        "an affirmative post-trial payment authorization.",
    ),
    (
        "ind_hn_ds_082",
        "fam_neg_multi_47",
        True,
        "negated_deposit",
        "Co-living security deposits of Rs. 25,000 carry zero non-refundable exit fee and return via "
        "IMPS within 5 days of key surrender.",
    ),
    (
        "ind_hn_ds_083",
        "fam_neg_multi_48",
        True,
        "negated_arbitration",
        "Borrowers never lose access to Banking Ombudsman or Consumer Commissions, and any arbitral "
        "tribunal requires joint neutral appointment.",
    ),
    (
        "ind_hn_ds_084",
        "fam_neg_multi_49",
        True,
        "negated_data_selling",
        "Metro smart-card travel logs are never sold to retail advertisers, employers, or third-party "
        "consumer-profiling brokers.",
    ),
    (
        "ind_hn_ds_085",
        "fam_neg_multi_50",
        True,
        "negated_data_selling",
        "Blood-donor registry contact details are used solely for emergency hospital matching and are "
        "never sold or licensed to commercial marketers.",
    ),
    (
        "ind_hn_ds_086",
        "fam_neg_multi_51",
        True,
        "negated_auto_renewal",
        "Language-app monthly plans send an RBI 24-hour pre-debit SMS with opt-out link and never "
        "disable in-app cancellation.",
    ),
    (
        "ind_hn_ds_087",
        "fam_neg_multi_52",
        True,
        "negated_deposit",
        "Solar net-metering security deposits are refunded 100% upon feasibility rejection without any "
        "processing forfeiture.",
    ),
    (
        "ind_hn_ds_088",
        "fam_neg_multi_53",
        True,
        "negated_arbitration",
        "Tenants in Bengaluru and Chennai never waive statutory Rent Court or Consumer Forum remedies "
        "under our standard residential lease.",
    ),
    (
        "ind_hn_ds_089",
        "fam_neg_multi_54",
        True,
        "negated_data_selling",
        "Pharmacy refill reminders never share or sell your chronic medication list with health-loan "
        "brokers, insurers, or ad networks.",
    ),
    (
        "ind_hn_ds_090",
        "fam_neg_multi_55",
        True,
        "negated_data_selling",
        "UPI QR soundbox merchants' daily settlement summaries are never sold to competing lenders or "
        "unaffiliated telemarketing brokers.",
    ),
]
