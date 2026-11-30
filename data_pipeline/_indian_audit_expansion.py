"""Post-audit Indian clause expansion using strictly new template families, frames, and brands."""

from __future__ import annotations

# Predatory tuple schema: (id, template_family, active_labels_tuple, category_hint, text)
EXPANSION_PREDATORY_CLAUSES: list[tuple[str, str, tuple[str, ...], str, str]] = [
    # =========================================================================
    # 1. NEW HIDDEN / NON-REFUNDABLE DEPOSIT FAMILIES (54 rows across 18 families)
    # =========================================================================
    # Family 1: Kochi / Kakkanad residential lease
    (
        "ind_hd_101",
        "fam_hd_kochi_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "At surrender of the Kakkanad flat, the Landlord shall retain Rs. 28,000 out of the interest-"
        "free advance towards exterior emulsion coating and tile acid-wash irrespective of actual wear.",
    ),
    (
        "ind_hd_102",
        "fam_hd_kochi_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "One-fourth of the INR 1,20,000 Panampilly Nagar rental caution deposit is earmarked as a "
        "compulsory non-refundable apartment restoration charge payable upon key return.",
    ),
    (
        "ind_hd_103",
        "fam_hd_kochi_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Vacating the Edappally residence prior to completing eleven months forfeits the entire "
        "Rs. 90,000 security advance even where a replacement tenant moves in immediately.",
    ),
    # Family 2: Coimbatore / Peelamedu house lease
    (
        "ind_hd_104",
        "fam_hd_coimbatore_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Upon expiry of this Peelamedu house tenancy, a fixed sum of INR 24,000 shall be deducted "
        "from the advance deposit for sump cleaning, borewell servicing, and lime-washing without bills.",
    ),
    (
        "ind_hd_105",
        "fam_hd_coimbatore_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Out of the ten-month rental advance of Rs. 1,60,000 in RS Puram, Rs. 32,000 stands "
        "automatically deducted at exit as standard woodwork and wall reconditioning charges.",
    ),
    (
        "ind_hd_106",
        "fam_hd_coimbatore_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Should the Lessee terminate the Saravanampatti villa lease before lock-in completion, the "
        "whole security deposit is confiscated without accounting for actual vacancy loss.",
    ),
    # Family 3: Chandigarh / Mohali independent floor lease
    (
        "ind_hd_107",
        "fam_hd_chandigarh_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "When handing back the Sector 35 first-floor portion, Rs. 21,000 from the security deposit "
        "will be permanently withheld towards modular-kitchen degreasing and distempering.",
    ),
    (
        "ind_hd_108",
        "fam_hd_chandigarh_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Tenants vacating the Mohali Phase-7 kothi forfeit 50% of their INR 70,000 caution deposit "
        "if keys are returned on any date other than the final day of the calendar term.",
    ),
    (
        "ind_hd_109",
        "fam_hd_chandigarh_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "A flat Rs. 18,500 lawn-levelling and bathroom-descaling fee is non-refundable and deducted "
        "automatically from the Panchkula house deposit irrespective of property upkeep.",
    ),
    # Family 4: Ahmedabad / Prahlad Nagar flat tenancy
    (
        "ind_hd_110",
        "fam_hd_ahmedabad_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Under this Prahlad Nagar rent note, one month's rent of Rs. 27,000 is non-refundable out "
        "of the two-month deposit to cover society transfer charges and interior repainting.",
    ),
    (
        "ind_hd_111",
        "fam_hd_ahmedabad_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Leaving the Bodakdev apartment during the initial nine-month period triggers 100% forfeiture "
        "of the INR 60,000 security deposit over and above notice rent.",
    ),
    (
        "ind_hd_112",
        "fam_hd_ahmedabad_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "At possession handover on SG Highway, the Owner will retain a flat Rs. 15,000 Split-AC gas "
        "top-up and curtain dry-cleaning levy from the tenant deposit without inspection proof.",
    ),
    # Family 5: Lucknow / Gomti Nagar residential lease
    (
        "ind_hd_113",
        "fam_hd_lucknow_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Out of the Rs. 45,000 security deposit for the Gomti Nagar Extension flat, Rs. 15,000 is "
        "treated as a non-refundable move-out whitewash and electrical-overhaul deduction.",
    ),
    (
        "ind_hd_114",
        "fam_hd_lucknow_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Failure to repaint every room with two coats of royal-grade acrylic before vacating Hazratganj "
        "entitles the Landlord to forfeit the entire security deposit of INR 50,000.",
    ),
    (
        "ind_hd_115",
        "fam_hd_lucknow_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Any delay beyond 5th of the month in paying water charges permits permanent confiscation of "
        "the Rs. 36,000 Indira Nagar tenancy caution sum.",
    ),
    # Family 6: Mysuru / Vijayanagar house rental
    (
        "ind_hd_116",
        "fam_hd_mysuru_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "In Vijayanagar Stage-2 tenancies, a compulsory painting deduction equal to one month's rent "
        "(INR 19,000) is subtracted from the advance deposit regardless of wall condition.",
    ),
    (
        "ind_hd_117",
        "fam_hd_mysuru_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Rs. 20,000 of the Kuvempunagar house security advance is strictly non-refundable towards "
        "overhead-tank chlorination, floor buffing, and gate-enamel work.",
    ),
    (
        "ind_hd_118",
        "fam_hd_mysuru_lease",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Early exit from the Gokulam residence forfeits 100% of the Rs. 1,10,000 caution money even "
        "when 60 days' prior notice is given.",
    ),
    # Family 7: Student boys' PG / hostel
    (
        "ind_hd_119",
        "fam_hd_pg_kota_boys",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Aashray Boys Residency in Talwandi treats Rs. 8,500 out of the Rs. 16,000 hostel security "
        "deposit as a non-refundable bed-fumigation and cupboard-varnish fee.",
    ),
    (
        "ind_hd_120",
        "fam_hd_pg_kota_boys",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Boarders checking out of Aashray Residency before the April exam session forfeit 100% of "
        "their caution deposit irrespective of room re-allotment.",
    ),
    (
        "ind_hd_121",
        "fam_hd_pg_kota_boys",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Hostel security deposits not claimed with original carbon receipts within 72 hours of final "
        "exam completion lapse permanently in favour of the warden office.",
    ),
    # Family 8: Working women's PG / hostel
    (
        "ind_hd_122",
        "fam_hd_pg_pune_womens",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "SakhiNivas Hinjewadi deducts a mandatory non-refundable Rs. 7,000 exit-housekeeping and "
        "mattress-steaming charge from every resident's INR 18,000 security deposit.",
    ),
    (
        "ind_hd_123",
        "fam_hd_pg_pune_womens",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Switching from twin-sharing to triple-sharing at SakhiNivas forfeits half of the existing "
        "caution deposit as an administrative reallocation levy.",
    ),
    (
        "ind_hd_124",
        "fam_hd_pg_pune_womens",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "If a resident vacates SakhiNivas during the 6-month minimum stay due to night-shift change, "
        "the full Rs. 18,000 security deposit stands confiscated.",
    ),
    # Family 9: Civil-services / UPSC coaching deposit
    (
        "ind_hd_125",
        "fam_hd_upsc_coaching",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Sankalp IAS Rajinder Nagar collects a Rs. 30,000 library-and-seat caution deposit that is "
        "strictly non-refundable once the student receives the orientation kit.",
    ),
    (
        "ind_hd_126",
        "fam_hd_upsc_coaching",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Deferring batch attendance to the next Prelims cycle at Sankalp IAS forfeits 100% of the "
        "INR 30,000 seat-reservation deposit.",
    ),
    (
        "ind_hd_127",
        "fam_hd_upsc_coaching",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Reading-room cubicles carry an INR 12,000 security deposit from which Rs. 5,000 is "
        "compulsorily retained at exit towards air-conditioning wear.",
    ),
    # Family 10: Chartered Accountancy residential batch deposit
    (
        "ind_hd_128",
        "fam_hd_ca_test_series",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "FinEdge CA Academy's Rs. 20,000 articleship-flexi caution deposit is non-refundable under "
        "any ground, even if ICAI exam dates clash with batch schedules.",
    ),
    (
        "ind_hd_129",
        "fam_hd_ca_test_series",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Withdrawing within 48 hours of demo attendance still results in complete forfeiture of the "
        "INR 15,000 FinEdge tablet-and-material security deposit.",
    ),
    (
        "ind_hd_130",
        "fam_hd_ca_test_series",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "A flat Rs. 6,000 depreciation charge is deducted from the student's encrypted-pendrive "
        "security deposit upon return regardless of working condition.",
    ),
    # Family 11: Home appliance rental subscription
    (
        "ind_hd_131",
        "fam_hd_appliance_sub",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "RentMantra Appliances withholds a mandatory Rs. 2,800 drum-descaling and compressor-check "
        "deduction from your Rs. 6,000 washing-machine security deposit upon pickup.",
    ),
    (
        "ind_hd_132",
        "fam_hd_appliance_sub",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Returning rented refrigerators before 12 months forfeits 100% of the INR 8,000 refundable "
        "deposit in addition to reverse-logistics charges.",
    ),
    (
        "ind_hd_133",
        "fam_hd_appliance_sub",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Minor external cabinet marks observed at RentMantra warehouse inspection forfeit the entire "
        "appliance security deposit without itemized repair quotes.",
    ),
    # Family 12: Bedroom furniture rental
    (
        "ind_hd_134",
        "fam_hd_furniture_sub",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "OakLoom Living deducts a flat 35% fabric-shampooing and wood-waxing fee from your INR 14,000 "
        "sofa-and-bed security deposit at subscription closure irrespective of condition.",
    ),
    (
        "ind_hd_135",
        "fam_hd_furniture_sub",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Relocating OakLoom rented furniture to another floor without paying our Rs. 4,000 crew fee "
        "voids and forfeits your entire security deposit.",
    ),
    (
        "ind_hd_136",
        "fam_hd_furniture_sub",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Out of the Rs. 10,000 study-desk caution deposit, Rs. 3,000 is non-refundable towards "
        "dismantling and packaging consumables.",
    ),
    # Family 13: Self-drive SUV rental deposit
    (
        "ind_hd_137",
        "fam_hd_selfdrive_suv",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "DriveTrail Self-Drive retains Rs. 3,500 out of every INR 10,000 refundable trip security "
        "deposit towards underbody wash, brake-pad wear, and FASTag reconciliation.",
    ),
    (
        "ind_hd_138",
        "fam_hd_selfdrive_suv",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Cancelling a confirmed weekend SUV booking fewer than 7 days before pickup forfeits 100% of "
        "the Rs. 10,000 refundable security deposit alongside trip tariff.",
    ),
    (
        "ind_hd_139",
        "fam_hd_selfdrive_suv",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Exceeding 110 km/h even once on vehicle GPS forfeits the entire Rs. 15,000 caution deposit "
        "regardless of safe, damage-free return.",
    ),
    # Family 14: Commuter two-wheeler monthly rental
    (
        "ind_hd_140",
        "fam_hd_twowheeler_rent",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "ScootGo Mobility deducts a compulsory Rs. 1,800 tyre-tread and engine-oil charge from your "
        "Rs. 5,000 scooter security deposit upon return regardless of kilometres ridden.",
    ),
    (
        "ind_hd_141",
        "fam_hd_twowheeler_rent",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Returning a monthly ScootGo vehicle even two days early forfeits the full Rs. 5,000 security "
        "deposit as an early-closure surcharge.",
    ),
    (
        "ind_hd_142",
        "fam_hd_twowheeler_rent",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Helmet-visor scratches or missing foot-mats trigger automatic forfeiture of half the two-"
        "wheeler caution deposit without bill proof.",
    ),
    # Family 15: Managed startup office suite
    (
        "ind_hd_143",
        "fam_hd_managed_suite",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "LaunchBay Workspaces deducts a mandatory INR 35,000 glass-partition buffing and access-card "
        "reset levy from the three-month security deposit when vacating private cabins.",
    ),
    (
        "ind_hd_144",
        "fam_hd_managed_suite",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Downsizing seat count at LaunchBay forfeits the proportionate security deposit of Rs. 24,000 "
        "per released desk unconditionally.",
    ),
    (
        "ind_hd_145",
        "fam_hd_managed_suite",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Twenty percent of the LaunchBay retainer deposit is non-refundable to cover HVAC duct "
        "sanitization and carpet shampooing upon exit.",
    ),
    # Family 16: Podcast & creator studio deposit
    (
        "ind_hd_146",
        "fam_hd_studio_pod",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "SoundLoft Studios retains Rs. 4,500 from your Rs. 12,000 equipment caution deposit after "
        "every shoot pack towards microphone foam replacement and acoustic-panel upkeep.",
    ),
    (
        "ind_hd_147",
        "fam_hd_studio_pod",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Postponing a studio slot due to artist illness forfeits 100% of the INR 12,000 refundable "
        "equipment security deposit.",
    ),
    (
        "ind_hd_148",
        "fam_hd_studio_pod",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Overrunning studio wrap-up by 15 minutes results in total confiscation of the lighting-"
        "gear caution deposit.",
    ),
    # Family 17: Lawn & farmhouse event booking
    (
        "ind_hd_149",
        "fam_hd_lawn_banquet",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Emerald Bagh Lawns treats INR 60,000 of the INR 1,50,000 event security deposit as a "
        "compulsory non-refundable turf-restoration and generator-standby deduction.",
    ),
    (
        "ind_hd_150",
        "fam_hd_lawn_banquet",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Cancelling an Emerald Bagh reception date even six months ahead forfeits 100% of the "
        "booking and caution deposits regardless of re-letting.",
    ),
    (
        "ind_hd_151",
        "fam_hd_lawn_banquet",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Hiring an external decorator at Emerald Bagh forfeits Rs. 50,000 of your refundable venue "
        "caution deposit automatically.",
    ),
    # Family 18: Convention hall & exhibition stall deposit
    (
        "ind_hd_152",
        "fam_hd_convention_expo",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Pragati Mandapam Trade Fair deducts a fixed Rs. 15,000 floor-tape removal and fascia "
        "disposal levy from every exhibitor's Rs. 40,000 refundable caution deposit.",
    ),
    (
        "ind_hd_153",
        "fam_hd_convention_expo",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Exhibitors dismantling stalls thirty minutes late forfeit their entire Rs. 40,000 caution "
        "deposit without right of appeal.",
    ),
    (
        "ind_hd_154",
        "fam_hd_convention_expo",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "If municipal authorities reschedule the trade expo, 50% of the exhibitor security deposit is "
        "permanently retained towards organizer overheads.",
    ),

    # =========================================================================
    # 2. NEW AUTO-RENEWAL TRAP FAMILIES (36 rows across 12 families)
    # =========================================================================
    # Family 1: Live cricket & regional sports OTT
    (
        "ind_ar_101",
        "fam_ar_cricket_ott",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Activating the Rs. 19 weekend match pass on SixerLive TV enrolls your UPI AutoPay in an "
        "automatic Rs. 999 quarterly sports pack after 48 hours without pre-debit SMS alerts.",
    ),
    (
        "ind_ar_102",
        "fam_ar_cricket_ott",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "SixerLive seasonal tournament passes auto-roll into annual INR 2,499 billing at midnight "
        "on finals day; web profile pages hide mandate cancellation during live series.",
    ),
    (
        "ind_ar_103",
        "fam_ar_cricket_ott",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Stopping SixerLive recurring charges requires mailing a physical cancellation slip to our "
        "Lower Parel office 21 days prior to the next quarterly cycle.",
    ),
    # Family 2: Vernacular kids' animation OTT
    (
        "ind_ar_104",
        "fam_ar_kids_toons_ott",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "ChampakToons 5-day free summer preview silently bills INR 1,599 annually on day six via "
        "saved card mandate with no 24-hour advance intimation.",
    ),
    (
        "ind_ar_105",
        "fam_ar_kids_toons_ott",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Removing the ChampakToons tablet app leaves annual auto-debit active until a parent completes "
        "a weekday voice-verification call with our retention agent.",
    ),
    (
        "ind_ar_106",
        "fam_ar_kids_toons_ott",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "ChampakToons annual renewals charge 14 days ahead of term expiry and disallow self-service "
        "cancellation once the pre-billing window opens.",
    ),
    # Family 3: Boutique Pilates & swim club
    (
        "ind_ar_107",
        "fam_ar_pilates_club",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Booking one introductory reformer session at CoreSculpt Bandra converts into a recurring "
        "INR 6,500 monthly e-NACH membership unless revoked in person within 72 hours.",
    ),
    (
        "ind_ar_108",
        "fam_ar_pilates_club",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "CoreSculpt quarterly swim-and-studio packs auto-renew via standing instruction unless a wet-"
        "signed exit letter is handed to the club manager 45 days before cycle end.",
    ),
    (
        "ind_ar_109",
        "fam_ar_pilates_club",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Email or WhatsApp opt-out messages are invalid at CoreSculpt; automated monthly NACH debits "
        "continue until physical surrender of the studio wristband.",
    ),
    # Family 4: Boxing & conditioning gym
    (
        "ind_ar_110",
        "fam_ar_boxing_mma",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "PunchLab 10-day conditioning trials roll automatically into a 12-month UPI AutoPay commitment "
        "of Rs. 2,799/month without pre-debit opt-out notification.",
    ),
    (
        "ind_ar_111",
        "fam_ar_boxing_mma",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Members cannot cancel PunchLab autopay through the app and must post a notarized medical "
        "or relocation certificate 30 days ahead of billing.",
    ),
    (
        "ind_ar_112",
        "fam_ar_boxing_mma",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Freezing your PunchLab attendance still triggers automatic annual renewal at full tariff "
        "unless cancelled at the front desk during billing week.",
    ),
    # Family 5: UPSC current-affairs edtech
    (
        "ind_ar_113",
        "fam_ar_upsc_current",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Downloading three free editorial PDFs on NitiPrep Daily activates an automatic Rs. 1,199 "
        "quarterly UPI AutoPay subscription on day four without separate confirmation.",
    ),
    (
        "ind_ar_114",
        "fam_ar_upsc_current",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "NitiPrep Mains mentorship packs auto-renew every six months at INR 8,499 via e-NACH unless "
        "a couriered cancellation reaches our Mukherjee Nagar office 30 days prior.",
    ),
    (
        "ind_ar_115",
        "fam_ar_upsc_current",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Portal account deactivation on NitiPrep archives notes but keeps recurring quarterly "
        "mandate debits running until telephone exit clearance.",
    ),
    # Family 6: Executive data-analytics upskilling
    (
        "ind_ar_116",
        "fam_ar_exec_analytics",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "DataBridge Pro's Rs. 99 weekend SQL masterclass silently enrolls learners in an INR 3,999 "
        "monthly career-track autopay starting Monday morning without prior alert.",
    ),
    (
        "ind_ar_117",
        "fam_ar_exec_analytics",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Cancelling DataBridge monthly billing requires completing a 45-minute advisor call between "
        "2:00 PM and 4:00 PM IST at least 20 days before charge date.",
    ),
    (
        "ind_ar_118",
        "fam_ar_exec_analytics",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Annual lab-cloud passes on DataBridge renew automatically 30 days before expiry without "
        "email notice and lock out online cancellation.",
    ),
    # Family 7: Equity-market business news app
    (
        "ind_ar_119",
        "fam_ar_market_wire",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "DalalPulse 14-day Rs. 19 trial converts automatically into a non-cancellable annual charge "
        "of INR 4,800 on your saved UPI mandate without pre-debit SMS.",
    ),
    (
        "ind_ar_120",
        "fam_ar_market_wire",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "DalalPulse Pro renewals execute automatically at standard rack rates 15 days prior to "
        "anniversary; turning off auto-renew requires Speed Post notice.",
    ),
    (
        "ind_ar_121",
        "fam_ar_market_wire",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Subscribers cannot revoke DalalPulse recurring billing from mobile settings and must visit "
        "or write to our Fort, Mumbai circulation desk.",
    ),
    # Family 8: Regional daily e-paper app
    (
        "ind_ar_122",
        "fam_ar_regional_epaper",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "PrabhatPatrika e-paper's free first-week access automatically initiates INR 249 monthly "
        "UPI AutoPay pulls from day eight without advance opt-out links.",
    ),
    (
        "ind_ar_123",
        "fam_ar_regional_epaper",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Stopping PrabhatPatrika digital renewals requires submitting subscriber ID proof by post "
        "30 days prior; app uninstall does not halt monthly charges.",
    ),
    (
        "ind_ar_124",
        "fam_ar_regional_epaper",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Festival combo packs of PrabhatPatrika roll automatically into full-price annual autopay "
        "at Rs. 2,700 without fresh consent.",
    ),
    # Family 9: Retail GST & barcode billing SaaS
    (
        "ind_ar_125",
        "fam_ar_gst_billing_saas",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "BillChakra POS 15-day shopkeeper trials auto-debit INR 5,499 annually via e-NACH on day "
        "sixteen without pre-transaction alert unless cancelled by courier.",
    ),
    (
        "ind_ar_126",
        "fam_ar_gst_billing_saas",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "BillChakra licenses renew automatically for 24-month terms unless written non-renewal "
        "notice on firm letterhead reaches Surat HQ 60 days ahead.",
    ),
    (
        "ind_ar_127",
        "fam_ar_gst_billing_saas",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Self-serve autopay cancellation is disabled on BillChakra merchant accounts; only regional "
        "distributors can submit termination tickets.",
    ),
    # Family 10: SMB attendance & payroll SaaS
    (
        "ind_ar_128",
        "fam_ar_hr_payroll_saas",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "VetanFlow HR's free 10-employee tier automatically upgrades and debits INR 1,999/month via "
        "standing instruction after 30 days without advance intimation.",
    ),
    (
        "ind_ar_129",
        "fam_ar_hr_payroll_saas",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Annual VetanFlow subscriptions auto-extend unless cancelled during a narrow window between "
        "50 and 40 days prior to term end via physical letter.",
    ),
    (
        "ind_ar_130",
        "fam_ar_hr_payroll_saas",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Deleting employee records on VetanFlow does not stop recurring quarterly UPI AutoPay "
        "billing until phone retention sign-off is completed.",
    ),
    # Family 11: Urban dating & matchmaking app
    (
        "ind_ar_131",
        "fam_ar_dating_spark",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Purchasing a Rs. 49 weekend profile boost on MilanSpark silently activates a weekly Rs. 499 "
        "Platinum auto-debit via UPI AutoPay without pre-debit alerts.",
    ),
    (
        "ind_ar_132",
        "fam_ar_dating_spark",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Hiding or deleting your MilanSpark dating profile leaves recurring monthly Rs. 1,599 "
        "charges active unless revoked via postal mail 15 days ahead.",
    ),
    (
        "ind_ar_133",
        "fam_ar_dating_spark",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "MilanSpark 3-month packs renew automatically at double the introductory tariff without "
        "advance reminder, with in-app cancel buttons disabled on Android.",
    ),
    # Family 12: Gadget & motor insurance add-on riders
    (
        "ind_ar_134",
        "fam_ar_gadget_insure_addon",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Complimentary 30-day screen-crack cover bundled at smartphone checkout auto-converts into "
        "an INR 1,799 annual e-NACH policy without pre-debit opt-out SMS.",
    ),
    (
        "ind_ar_135",
        "fam_ar_gadget_insure_addon",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "RoadAssist 24x7 motor riders auto-renew annually on your saved card 20 days before policy "
        "expiry without prior notice, cancellable only by visiting an inspection branch.",
    ),
    (
        "ind_ar_136",
        "fam_ar_gadget_insure_addon",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Opting out of ShieldCare extended-warranty autopay requires posting a signed physical "
        "endorsement form 30 days ahead; online portal cancellation is unavailable.",
    ),
]

# Hard-negative counterpart tuple schema: (id, template_family, is_negated_safe, category_hint, text)
EXPANSION_FAIR_CLAUSES: list[tuple[str, str, bool, str, str]] = [
    # =========================================================================
    # 3A. NEW FAIR DEPOSIT COUNTERPARTS (24 rows across 8 new families)
    # =========================================================================
    # Fair Deposit Family 1: Urban residential tenancy escrow & joint check
    (
        "ind_hn_hd_101",
        "fam_fair_hd_v2_escrow",
        False,
        "fair_deposit",
        "Within five banking days of handing over apartment keys in Alwarpet, the Lessor shall "
        "transfer the entire Rs. 1,20,000 advance by RTGS after adjusting only mutually signed "
        "utility arrears and contractor-billed breakage.",
    ),
    (
        "ind_hn_hd_102",
        "fam_fair_hd_v2_escrow",
        True,
        "fair_deposit",
        "Routine interior touch-up painting and age-related floor dullness remain the Owner's "
        "responsibility and are excluded from security deposit deductions.",
    ),
    (
        "ind_hn_hd_103",
        "fam_fair_hd_v2_escrow",
        False,
        "fair_deposit",
        "A dated photographic inventory signed at move-in governs exit inspection, ensuring 100% "
        "deposit return when fixtures match handover condition save ordinary wear.",
    ),
    # Fair Deposit Family 2: Flexible lock-in & relocation deposit protection
    (
        "ind_hn_hd_104",
        "fam_fair_hd_v2_reloc",
        False,
        "fair_deposit",
        "Tenants transferred outside Pune during the initial term may exit with 30 days' written "
        "notice and receive full refund of their INR 90,000 security deposit at key handover.",
    ),
    (
        "ind_hn_hd_105",
        "fam_fair_hd_v2_reloc",
        True,
        "fair_deposit",
        "Early termination after serving the agreed one-month notice triggers zero forfeiture of "
        "the residential caution deposit.",
    ),
    (
        "ind_hn_hd_106",
        "fam_fair_hd_v2_reloc",
        False,
        "fair_deposit",
        "Should the Landlord delay deposit settlement beyond 7 calendar days after vacant possession, "
        "the balance carries 9% annual interest until credited via UPI or NEFT.",
    ),
    # Fair Deposit Family 3: Student PG & hostel transparent caution return
    (
        "ind_hn_hd_107",
        "fam_fair_hd_v2_hostel",
        False,
        "fair_deposit",
        "Vidyarthi Nivas credits the full Rs. 15,000 hostel caution deposit back to the parent's "
        "bank account within 4 working days of room key and ID-card return.",
    ),
    (
        "ind_hn_hd_108",
        "fam_fair_hd_v2_hostel",
        True,
        "fair_deposit",
        "Mattress sanitization, room whitewashing, and common-corridor upkeep are covered by monthly "
        "rent without any exit cut from student caution money.",
    ),
    (
        "ind_hn_hd_109",
        "fam_fair_hd_v2_hostel",
        False,
        "fair_deposit",
        "Boarders vacating mid-semester on medical grounds receive a complete refund of their "
        "security deposit plus pro-rata unutilized mess advance within 7 days.",
    ),
    # Fair Deposit Family 4: Coaching & professional exam cooling-off refund
    (
        "ind_hn_hd_110",
        "fam_fair_hd_v2_academy",
        False,
        "fair_deposit",
        "Aspirants withdrawing within 15 days of batch commencement receive a 100% refund of the "
        "Rs. 25,000 seat-and-library deposit via NEFT within 7 working days.",
    ),
    (
        "ind_hn_hd_111",
        "fam_fair_hd_v2_academy",
        False,
        "fair_deposit",
        "Returning the library smart-card at course completion releases the full INR 8,000 caution "
        "deposit at the accounts counter on the same afternoon.",
    ),
    (
        "ind_hn_hd_112",
        "fam_fair_hd_v2_academy",
        True,
        "fair_deposit",
        "Batch schedule changes initiated by the institute entitle enrolled students to opt out with "
        "complete refund of all deposits without administrative deductions.",
    ),
    # Fair Deposit Family 5: Home appliance & furniture subscription return
    (
        "ind_hn_hd_113",
        "fam_fair_hd_v2_home_sub",
        False,
        "fair_deposit",
        "Upon doorstep pickup of rented appliances, CasaCycle initiates an instant IMPS refund of "
        "your Rs. 5,000 refundable deposit once basic power-on status is verified.",
    ),
    (
        "ind_hn_hd_114",
        "fam_fair_hd_v2_home_sub",
        True,
        "fair_deposit",
        "Standard upholstery softening, minor hairline scuffs, and routine filter cleaning are "
        "absorbed by CasaCycle without reducing your furniture deposit refund.",
    ),
    (
        "ind_hn_hd_115",
        "fam_fair_hd_v2_home_sub",
        False,
        "fair_deposit",
        "Ending a monthly furniture plan after the first billing cycle carries full security deposit "
        "reimbursement within 72 hours of pickup.",
    ),
    # Fair Deposit Family 6: Self-drive car & scooter rental deposit release
    (
        "ind_hn_hd_116",
        "fam_fair_hd_v2_mobility",
        False,
        "fair_deposit",
        "RoadCraft Rentals releases the pre-authorized INR 5,000 trip deposit automatically within "
        "24 hours of vehicle drop-off after settling actual toll FASTag pass-throughs.",
    ),
    (
        "ind_hn_hd_117",
        "fam_fair_hd_v2_mobility",
        True,
        "fair_deposit",
        "Routine exterior car washing, tyre wear, and periodic oil service are included in trip "
        "tariffs and cannot be deducted from your refundable caution deposit.",
    ),
    (
        "ind_hn_hd_118",
        "fam_fair_hd_v2_mobility",
        False,
        "fair_deposit",
        "Bookings cancelled more than 24 hours prior to pickup receive a 100% refund of both trip "
        "advance and security deposit to the source UPI handle.",
    ),
    # Fair Deposit Family 7: Co-working & studio refundable retainer
    (
        "ind_hn_hd_119",
        "fam_fair_hd_v2_workspace",
        False,
        "fair_deposit",
        " SquareDesk refunds the two-month cabin retainer in full within 7 business days of access-"
        "badge return, deducting only unpaid café or printing invoices.",
    ),
    (
        "ind_hn_hd_120",
        "fam_fair_hd_v2_workspace",
        True,
        "fair_deposit",
        "Teams scaling down desk count receive proportionate refund of per-seat security deposits "
        "on the next billing cycle without exit surcharges.",
    ),
    (
        "ind_hn_hd_121",
        "fam_fair_hd_v2_workspace",
        False,
        "fair_deposit",
        "Creator-studio gear deposits of Rs. 10,000 are released immediately at pack-up sign-off "
        "once lenses and microphones are accounted for.",
    ),
    # Fair Deposit Family 8: Event, banquet & exhibition booking deposits
    (
        "ind_hn_hd_122",
        "fam_fair_hd_v2_banquet",
        False,
        "fair_deposit",
        "Hall caution money of INR 50,000 held against property damage is refunded within 48 hours "
        "post-event via NEFT, with itemized vendor bills required for any breakage claim.",
    ),
    (
        "ind_hn_hd_123",
        "fam_fair_hd_v2_banquet",
        False,
        "fair_deposit",
        "Event cancellations notified 45 days ahead receive a full booking-deposit refund within "
        "10 working days, or free date rescheduling within 12 months at the client's choice.",
    ),
    (
        "ind_hn_hd_124",
        "fam_fair_hd_v2_banquet",
        True,
        "fair_deposit",
        "Standard post-banquet sweeping and turf watering are included in venue hire without any "
        "deduction from the client's refundable caution deposit.",
    ),

    # =========================================================================
    # 3B. NEW FAIR AUTO-RENEWAL COUNTERPARTS (21 rows across 7 new families)
    # =========================================================================
    # Fair Auto-Renewal Family 1: OTT & sports streaming RBI-compliant autopay
    (
        "ind_hn_ar_101",
        "fam_fair_ar_v2_ott",
        False,
        "fair_auto_renewal",
        "GoalStream dispatches an SMS and email pre-debit intimation 24 hours ahead of every Rs. 499 "
        "quarterly UPI AutoPay pull, complete with a single-tap pause or cancel link.",
    ),
    (
        "ind_hn_ar_102",
        "fam_fair_ar_v2_ott",
        True,
        "fair_auto_renewal",
        "Weekend match passes on GoalStream are standalone one-time purchases and expire cleanly at "
        "stumps without creating any recurring mandate.",
    ),
    (
        "ind_hn_ar_103",
        "fam_fair_ar_v2_ott",
        False,
        "fair_auto_renewal",
        "Cancelling an annual streaming plan mid-year stops future renewals immediately while keeping "
        "playback active through the paid period, or refunds unused quarters pro-rata within 5 days.",
    ),
    # Fair Auto-Renewal Family 2: Boutique fitness & gym transparent billing
    (
        "ind_hn_ar_104",
        "fam_fair_ar_v2_fitness",
        False,
        "fair_auto_renewal",
        "StrideClub members can toggle monthly e-NACH auto-renewal off anytime from the mobile app "
        "up to 24 hours before the 1st of the month without visiting the studio.",
    ),
    (
        "ind_hn_ar_105",
        "fam_fair_ar_v2_fitness",
        True,
        "fair_auto_renewal",
        "Introductory 7-day fitness passes require zero card or UPI mandate registration and end "
        "automatically unless you choose a membership plan afterward.",
    ),
    (
        "ind_hn_ar_106",
        "fam_fair_ar_v2_fitness",
        False,
        "fair_auto_renewal",
        "Pausing your gym membership for travel automatically suspends scheduled NACH debits for the "
        "selected months with instant SMS confirmation.",
    ),
    # Fair Auto-Renewal Family 3: Upskilling & exam-prep honest trial
    (
        "ind_hn_ar_107",
        "fam_fair_ar_v2_edtech",
        True,
        "fair_auto_renewal",
        "Accessing free current-affairs digests or sample tests on MeritPath requires no payment "
        "instrument and terminates without automatic billing.",
    ),
    (
        "ind_hn_ar_108",
        "fam_fair_ar_v2_edtech",
        False,
        "fair_auto_renewal",
        "Subscribers on MeritPath monthly plans receive an RBI 24-hour pre-debit notification before "
        "each INR 799 charge and may cancel online in two clicks without advisor calls.",
    ),
    (
        "ind_hn_ar_109",
        "fam_fair_ar_v2_edtech",
        False,
        "fair_auto_renewal",
        "Accidental renewal charges disputed within 7 days of billing qualify for a 100% no-questions-"
        "asked reversal to the original bank or UPI account.",
    ),
    # Fair Auto-Renewal Family 4: Business news & e-paper self-serve control
    (
        "ind_hn_ar_110",
        "fam_fair_ar_v2_news",
        False,
        "fair_auto_renewal",
        "BazaarChronicle emails a clear tariff reminder 7 days prior and an SMS opt-out link 24 hours "
        "prior to annual renewal of Rs. 1,999, with one-click web cancellation.",
    ),
    (
        "ind_hn_ar_111",
        "fam_fair_ar_v2_news",
        True,
        "fair_auto_renewal",
        "Promotional Rs. 49 trial months conclude without automatic migration onto higher-priced "
        "annual tariffs unless you explicitly authorize a new mandate.",
    ),
    (
        "ind_hn_ar_112",
        "fam_fair_ar_v2_news",
        False,
        "fair_auto_renewal",
        "Readers who cancel annual e-paper plans receive a pro-rata refund for full unserved months "
        "credited within 5 working days.",
    ),
    # Fair Auto-Renewal Family 5: SMB GST & HR SaaS transparent renewal
    (
        "ind_hn_ar_113",
        "fam_fair_ar_v2_saas",
        False,
        "fair_auto_renewal",
        "KhataPulse SaaS keeps annual auto-renewal opt-in at checkout, dispatches 30-day, 7-day, "
        "and 24-hour pre-debit notices, and provides a one-click Cancel Plan button in Admin Billing.",
    ),
    (
        "ind_hn_ar_114",
        "fam_fair_ar_v2_saas",
        True,
        "fair_auto_renewal",
        "Free 14-day POS trials downgrade gracefully to read-only export mode at expiry without "
        "charging any saved card or e-NACH account.",
    ),
    (
        "ind_hn_ar_115",
        "fam_fair_ar_v2_saas",
        False,
        "fair_auto_renewal",
        "Closing your merchant workspace automatically revokes linked recurring billing mandates and "
        "generates an instant GST credit note for any unused prepaid quarter.",
    ),
    # Fair Auto-Renewal Family 6: Dating & social app symmetric cancellation
    (
        "ind_hn_ar_116",
        "fam_fair_ar_v2_dating",
        True,
        "fair_auto_renewal",
        "Single profile boosts on TruePair are one-off UPI payments of Rs. 59 and do not enroll you "
        "in weekly or monthly recurring plans.",
    ),
    (
        "ind_hn_ar_117",
        "fam_fair_ar_v2_dating",
        False,
        "fair_auto_renewal",
        "Deleting or deactivating your TruePair profile immediately cancels active UPI AutoPay "
        "renewals, and standalone mandate cancellation is always open in Settings.",
    ),
    (
        "ind_hn_ar_118",
        "fam_fair_ar_v2_dating",
        False,
        "fair_auto_renewal",
        "Every monthly Rs. 699 renewal is preceded by a 24-hour SMS pre-debit alert stating the exact "
        "tariff and direct cancellation URL.",
    ),
    # Fair Auto-Renewal Family 7: Insurance add-on & extended warranty opt-in
    (
        "ind_hn_ar_119",
        "fam_fair_ar_v2_insure",
        True,
        "fair_auto_renewal",
        "Complimentary 30-day gadget protection included at purchase expires automatically at zero "
        "cost without converting into a paid annual e-NACH policy.",
    ),
    (
        "ind_hn_ar_120",
        "fam_fair_ar_v2_insure",
        False,
        "fair_auto_renewal",
        "Policyholders who opt into annual roadside-assistance renewal receive a 15-day free-look "
        "full-refund window plus a 24-hour pre-debit notification with one-click online opt-out.",
    ),
    (
        "ind_hn_ar_121",
        "fam_fair_ar_v2_insure",
        False,
        "fair_auto_renewal",
        "Extended-warranty autopay mandates can be revoked anytime from our customer portal or "
        "directly inside your UPI app without branch visits or physical forms.",
    ),
]
