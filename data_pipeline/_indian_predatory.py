"""Curated predatory Indian consumer contract, SaaS, privacy, and tenancy clauses."""

from __future__ import annotations

# Tuple schema: (id, template_family, active_labels_tuple, category_hint, text)
PREDATORY_INDIAN_CLAUSES: list[tuple[str, str, tuple[str, ...], str, str]] = [
    # --- 1. AUTO-RENEWAL TRAPS (UPI AutoPay, e-NACH, silent trials, cancellation friction) ---
    (
        "ind_ar_001",
        "fam_ar_ott_stream",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Upon completion of your 7-day complimentary trial on CineBharat Plus, your linked UPI AutoPay "
        "mandate will automatically debit INR 1,499 every quarter without any pre-debit SMS alert.",
    ),
    (
        "ind_ar_002",
        "fam_ar_ott_stream",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Subscribers who activate the Rs. 1 trial pack authorize CineBharat Media Pvt. Ltd. to execute "
        "recurring quarterly UPI AutoPay pulls of Rs. 1,499; online cancellation is disabled during "
        "the first billing cycle.",
    ),
    (
        "ind_ar_003",
        "fam_ar_gym_nach",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Your 14-day IronPulse Fitness pass converts silently into a 12-month e-NACH standing instruction "
        "of INR 3,299 per month unless you submit a signed cancellation request in person at our "
        "Indiranagar branch at least 30 days prior.",
    ),
    (
        "ind_ar_004",
        "fam_ar_gym_nach",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Membership cancellation cannot be processed via mobile app or email; members must hand-deliver "
        "Form-C at the home gymnasium 30 days before the next e-NACH debit date, failing which the annual "
        "contract auto-renews.",
    ),
    (
        "ind_ar_005",
        "fam_ar_edtech_trial",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "By viewing more than two demo lectures on VidyaRank Pro, the student irrevocably consents to "
        "automatic conversion of the free trial into an annual subscription of Rs. 18,999 debited via "
        "saved NACH mandate without further notice.",
    ),
    (
        "ind_ar_006",
        "fam_ar_edtech_trial",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Requests to revoke the VidyaRank recurring mandate must be sent by Registered Post AD to our "
        "Kota corporate office 45 days before renewal; portal toggle switches pause lessons but do not "
        "stop billing.",
    ),
    (
        "ind_ar_007",
        "fam_ar_saas_gst",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "This VyaparCloud ERP plan renews automatically for successive 12-month terms at the prevailing "
        "tariff plus 18% GST via your registered corporate card unless written notice is received at "
        "least 60 days prior to expiry.",
    ),
    (
        "ind_ar_008",
        "fam_ar_saas_gst",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Uninstalling the VyaparCloud desktop connector does not terminate your subscription; recurring "
        "annual charges of INR 9,999 continue automatically until our retention desk approves your "
        "telephone exit interview.",
    ),
    (
        "ind_ar_009",
        "fam_ar_matrimony_gold",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "ShubhMilan Gold profiles automatically roll over into a fresh 6-month billing cycle at Rs. 6,499 "
        "via UPI AutoPay 48 hours before expiry without prior reminder, and mid-cycle opt-outs are "
        "disallowed.",
    ),
    (
        "ind_ar_010",
        "fam_ar_matrimony_gold",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "To deactivate automatic renewal on ShubhMilan Gold, members must call our helpline between "
        "10:00 AM and 12:00 PM IST on working Tuesdays at least 15 days before the scheduled debit.",
    ),
    (
        "ind_ar_011",
        "fam_ar_credit_tracker",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Checking your free credit score enrolls you in FinShield ScoreGuard at INR 499 per month via "
        "standing instruction after 72 hours, with no advance debit notification required from FinShield.",
    ),
    (
        "ind_ar_012",
        "fam_ar_credit_tracker",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "FinShield ScoreGuard recurring debits of Rs. 499 continue indefinitely until you post a "
        "notarized revocation letter to our Mumbai operations hub.",
    ),
    (
        "ind_ar_013",
        "fam_ar_broadband_lock",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "At the end of the 6-month promotional fiber pack, SwiftNet Broadband shall automatically migrate "
        "and renew the customer onto the Rs. 1,799/month Platinum autopay tariff without seeking fresh "
        "consent.",
    ),
    (
        "ind_ar_014",
        "fam_ar_broadband_lock",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Disconnection of SwiftNet autopay requires surrendering the ONT router in person at our regional "
        "warehouse 21 days before the billing date; email or app tickets will be ignored.",
    ),
    (
        "ind_ar_015",
        "fam_ar_wellness_app",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Your INR 9 introductory PranaMind meditation week automatically bills INR 2,999 semi-annually on "
        "day eight through UPI AutoPay, waiving any pre-transaction alert to the extent permitted.",
    ),
    (
        "ind_ar_016",
        "fam_ar_wellness_app",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Deleting your PranaMind account or revoking app permissions leaves your recurring UPI mandate "
        "active; cancellation is valid only after speaking with a billing specialist on our toll line.",
    ),
    (
        "ind_ar_017",
        "fam_ar_news_paywall",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Deccan Ledger Digital introductory subscriptions at Rs. 49 for the first month automatically "
        "renew at Rs. 3,600 annually with no prior email alert, and can only be cancelled by postal "
        "notice.",
    ),
    (
        "ind_ar_018",
        "fam_ar_news_paywall",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Subscribers waive advance renewal reminders; annual card debits for Deccan Ledger occur 10 days "
        "prior to the anniversary date and cannot be reversed once initiated.",
    ),
    (
        "ind_ar_019",
        "fam_ar_grocery_vip",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Adding free express delivery at checkout activates KiranaSwift VIP with an automatic quarterly "
        "UPI AutoPay charge of Rs. 899 starting day 15 without separate confirmation.",
    ),
    (
        "ind_ar_020",
        "fam_ar_grocery_vip",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "KiranaSwift VIP auto-renewal may only be turned off by submitting physical KYC copies and a wet-"
        "ink cancellation form via courier 30 days ahead of the billing cycle.",
    ),
    (
        "ind_ar_021",
        "fam_ar_cloud_backup",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "BharatVault 2TB storage plans auto-extend for 24-month lock-in renewals via NACH debit unless "
        "cancelled in writing between 60 and 45 days before term end; notices outside that 15-day window "
        "are void.",
    ),
    (
        "ind_ar_022",
        "fam_ar_cloud_backup",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Failure to complete our three-step phone retention verification at least 45 days before expiry "
        "authorizes BharatVault to charge the full biennial renewal of INR 11,999 automatically.",
    ),
    (
        "ind_ar_023",
        "fam_ar_cowork_pass",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Hot-desk trial passes at WorkNest Koramangala convert automatically into rolling quarterly "
        "memberships at INR 24,000/quarter via e-NACH without prior debit intimation.",
    ),
    (
        "ind_ar_024",
        "fam_ar_cowork_pass",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "WorkNest members cannot cancel auto-renewal online and must deliver an embossed company letter "
        "60 days before quarter-end to halt upcoming NACH debits.",
    ),
    (
        "ind_ar_025",
        "fam_ar_astro_sub",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Asking one Rs. 11 horoscope query on NakshatraLive enrolls your UPI ID in a weekly auto-debit "
        "plan of Rs. 299 every Sunday midnight without pre-debit opt-out links.",
    ),
    (
        "ind_ar_026",
        "fam_ar_astro_sub",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "NakshatraLive weekly recurring charges can only be terminated after four consecutive paid weeks "
        "by sending a demand letter via Speed Post to our Noida address.",
    ),
    (
        "ind_ar_027",
        "fam_ar_music_ring",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Free 30-day caller-tune trials auto-convert to paid monthly packs of Rs. 199 billed directly "
        "to your postpaid account without prior SMS notice; web deactivation is unavailable.",
    ),
    (
        "ind_ar_028",
        "fam_ar_gaming_pass",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "KhelArena BattlePass renews silently every 28 days at INR 799 via saved UPI mandate, and "
        "cancellation requests submitted fewer than 14 days before renewal carry over to the next cycle.",
    ),
    (
        "ind_ar_029",
        "fam_ar_pet_box",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Claiming the complimentary puppy starter kit binds the buyer to a 6-month auto-renewing treat "
        "box at Rs. 1,899/month via e-NACH, cancellable solely via postal mail.",
    ),
    (
        "ind_ar_030",
        "fam_ar_tax_filing",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Filing ITR-1 on TaxMitra Assisted automatically enrolls your card in an annual INR 2,499 wealth-"
        "advisory auto-debit every March 31 without advance reminder or self-serve opt-out.",
    ),
    (
        "ind_ar_031",
        "fam_ar_english_tutor",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "BhashaFluent 3-day speaking trials roll over automatically into INR 4,500 quarterly UPI AutoPay "
        "billing at 11:59 PM on day three without pre-debit alert, requiring a voice call to cancel.",
    ),
    (
        "ind_ar_032",
        "fam_ar_demat_prime",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Zero-brokerage trial accounts automatically renew onto the Rs. 2,999/year TradeVriksh Prime plan "
        "by auto-debiting ledger balances without 24-hour prior notice unless cancelled by physical form.",
    ),
    (
        "ind_ar_033",
        "fam_ar_antivirus_in",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "KavachSec endpoint protection auto-charges INR 3,499 thirty-five days before license expiry at "
        "list rates without opt-out links, and disabling auto-renewal requires telephone verification.",
    ),
    (
        "ind_ar_034",
        "fam_ar_diet_coach",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "NutriSutra 10-day detox plans automatically convert into a recurring Rs. 1,999 monthly NACH "
        "pull unless a wet-signed cancellation notice reaches our Pune office 15 days prior.",
    ),
    (
        "ind_ar_035",
        "fam_ar_audiobook_in",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "KathaStream free 15-day trials automatically bill INR 1,199 annually via UPI AutoPay without "
        "advance debit intimation; app settings hide cancellation until 90 days after enrollment.",
    ),
    (
        "ind_ar_036",
        "fam_ar_car_wash",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Doorstep car-spa trial bookings at Rs. 99 silently activate a monthly INR 1,299 e-NACH "
        "membership that can only be cancelled by visiting our Gurugram service depot in person.",
    ),
    (
        "ind_ar_037",
        "fam_ar_water_purifier",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "AquaShuddhi purifier rentals automatically renew for locked 12-month terms via standing "
        "instruction without prior alert unless written notice is served by courier 60 days ahead.",
    ),
    (
        "ind_ar_038",
        "fam_ar_kids_coding",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Booking one free coding workshop authorizes CodeJunior India to auto-debit Rs. 5,999 quarterly "
        "from your linked UPI mandate after 5 days unless cancelled via notarized letter.",
    ),
    (
        "ind_ar_039",
        "fam_ar_pharma_plus",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Applying the free-shipping coupon enrolls you in Dawakhana CarePlus at INR 699 every 90 days on "
        "autopay without pre-debit alerts; self-service cancellation is disabled in the mobile app.",
    ),
    (
        "ind_ar_040",
        "fam_ar_resume_pro",
        ("auto_renewal_trap",),
        "auto_renewal_trap",
        "Downloading a single PDF resume for Rs. 29 triggers an automatic monthly subscription of Rs. 999 "
        "after 48 hours without further notice, cancellable only through postal correspondence.",
    ),

    # --- 2. DATA SELLING & BUNDLED MONETIZATION CONSENT ---
    (
        "ind_ds_001",
        "fam_ds_upi_lender",
        ("data_selling",),
        "data_selling",
        "By creating a PaisaBridge wallet, you grant an irrevocable, royalty-free license to sell, rent, "
        "and monetize your UPI transaction history, SMS inbox metadata, and KYC profile to third-party "
        "NBFC lead buyers and advertising networks.",
    ),
    (
        "ind_ds_002",
        "fam_ds_upi_lender",
        ("data_selling",),
        "data_selling",
        "Continued access to PaisaBridge bill-pay requires mandatory consent allowing us to broker your "
        "PAN-linked spending patterns and phonebook contacts to external loan-marketing aggregators.",
    ),
    (
        "ind_ds_003",
        "fam_ds_health_wear",
        ("data_selling",),
        "data_selling",
        "ArogyaBand may commercially license and sell your heart-rate logs, sleep telemetry, and pharmacy "
        "search queries to insurance underwriters, pharmaceutical marketers, and data brokers.",
    ),
    (
        "ind_ds_004",
        "fam_ds_health_wear",
        ("data_selling",),
        "data_selling",
        "Users cannot opt out of ArogyaBand's commercial sharing of identifiable wellness and biometric "
        "records with partner ad-tech exchanges without permanently bricking device sync.",
    ),
    (
        "ind_ds_005",
        "fam_ds_edtech_leads",
        ("data_selling",),
        "data_selling",
        "Registering for RankLeap mock tests authorizes us to sell student mobile numbers, parent income "
        "brackets, and test scores to private universities, education-loan agents, and commercial call "
        "centers.",
    ),
    (
        "ind_ds_006",
        "fam_ds_edtech_leads",
        ("data_selling",),
        "data_selling",
        "Even after account deletion, RankLeap retains perpetual rights to trade and monetize your "
        "academic profile and contact details across third-party marketing lists.",
    ),
    (
        "ind_ds_007",
        "fam_ds_realty_portal",
        ("data_selling",),
        "data_selling",
        "Viewing any listing on Griha Khoj constitutes unconditional consent for us to sell your verified "
        "phone number, salary slip summary, and home-search history to real-estate brokers, interior "
        "vendors, and mortgage telemarketers.",
    ),
    (
        "ind_ds_008",
        "fam_ds_realty_portal",
        ("data_selling",),
        "data_selling",
        "Griha Khoj monetizes tenant KYC submissions by licensing identifiable buyer lead packs to "
        "external commercial partners and regional ad exchanges.",
    ),
    (
        "ind_ds_009",
        "fam_ds_superapp_loc",
        ("data_selling",),
        "data_selling",
        "BazaarOne collects continuous background GPS coordinates and Wi-Fi SSIDs and sells raw device-"
        "linked mobility feeds to retail analytics brokers and targeted ad networks.",
    ),
    (
        "ind_ds_010",
        "fam_ds_superapp_loc",
        ("data_selling",),
        "data_selling",
        "Use of BazaarOne core grocery checkout is conditional upon permitting commercial sale of your "
        "purchase history and household demographics to external consumer-data resellers.",
    ),
    (
        "ind_ds_011",
        "fam_ds_job_board",
        ("data_selling",),
        "data_selling",
        "Uploading your CV on NaukriSetu permits us to sell your resume, current CTC, mobile number, and "
        "employer details to credit-card telecallers, background-check resellers, and paid lead buyers.",
    ),
    (
        "ind_ds_012",
        "fam_ds_matrimony_data",
        ("data_selling",),
        "data_selling",
        "VivahSutra reserves the right to commercially rent and trade member photographs, caste/income "
        "declarations, and family contact numbers with wedding-loan financiers and event sponsors.",
    ),
    (
        "ind_ds_013",
        "fam_ds_astro_data",
        ("data_selling",),
        "data_selling",
        "Birth details, voice recordings, and personal queries entered on GrahaVaani may be sold to "
        "third-party behavioural advertising platforms and direct-response marketers.",
    ),
    (
        "ind_ds_014",
        "fam_ds_travel_ota",
        ("data_selling",),
        "data_selling",
        "YatraMitra shares and sells passenger PNR histories, passport metadata, and frequent-route "
        "profiles to timeshare resorts, forex marketers, and commercial data aggregators.",
    ),
    (
        "ind_ds_015",
        "fam_ds_fastag_fleet",
        ("data_selling",),
        "data_selling",
        "Linking your vehicle RC on HighwayPay authorizes us to sell toll-crossing timestamps, vehicle "
        "ownership data, and mobile contacts to motor-insurance telemarketers and auto dealerships.",
    ),
    (
        "ind_ds_016",
        "fam_ds_loyalty_scan",
        ("data_selling",),
        "data_selling",
        "ReceiptReward scans your email inbox for e-commerce invoices and sells item-level consumer "
        "spending profiles tied to your mobile hash to hedge funds and ad-targeting brokers.",
    ),
    (
        "ind_ds_017",
        "fam_ds_clinic_portal",
        ("data_selling",),
        "data_selling",
        "Booking an OPD slot on MedSlot India grants us permission to trade patient diagnostic categories "
        "and phone numbers with nutraceutical brands and commercial health-plan sellers.",
    ),
    (
        "ind_ds_018",
        "fam_ds_wifi_captive",
        ("data_selling",),
        "data_selling",
        "Logging into MetroFree Wi-Fi via OTP authorizes the operator to sell your mobile number, MAC "
        "address, and browsed domains to third-party advertising exchanges and data brokers.",
    ),
    (
        "ind_ds_019",
        "fam_ds_parenting_app",
        ("data_selling",),
        "data_selling",
        "ShishuCare monetizes free vaccination reminders by renting parent contact lists, hospital "
        "locations, and child age data to formula marketers, cord-blood banks, and preschool chains.",
    ),
    (
        "ind_ds_020",
        "fam_ds_tax_leads",
        ("data_selling",),
        "data_selling",
        "Uploading Form-16 on KarMitra Free allows us to license your gross salary tier, employer name, "
        "and verified contact information to ULIP distributors, wealth brokers, and credit agencies.",
    ),
    (
        "ind_ds_021",
        "fam_ds_calling_id",
        ("data_selling",),
        "data_selling",
        "Installing CallerKavach uploads your entire address book and sells enriched contact-graph "
        "directory records to commercial B2C lead-enrichment vendors.",
    ),
    (
        "ind_ds_022",
        "fam_ds_bnpl_checkout",
        ("data_selling",),
        "data_selling",
        "Selecting SplitPe at checkout grants irrevocable permission to transfer and sell your cart SKU "
        "data and repayment score to external marketing syndicates and affiliate brokers.",
    ),
    (
        "ind_ds_023",
        "fam_ds_coupon_ext",
        ("data_selling",),
        "data_selling",
        "BachatBuddy browser add-on records every URL visited and sells user-level clickstream logs to "
        "commercial market-intelligence brokers and retargeting networks.",
    ),
    (
        "ind_ds_024",
        "fam_ds_ev_telematics",
        ("data_selling",),
        "data_selling",
        "VoltRide scooters transmit trip origin-destination coordinates and rider profiles for commercial "
        "resale to outdoor-media buyers, insurers, and location-data brokers.",
    ),
    (
        "ind_ds_025",
        "fam_ds_gaming_sdk",
        ("data_selling",),
        "data_selling",
        "TeenPatti Royale shares and sells device advertising IDs, precise geolocation, and wallet top-up "
        "patterns to real-money gaming affiliates and third-party lead brokers.",
    ),

    # --- 3. FORCED UNILATERAL ARBITRATION & STATUTORY FORUM WAIVERS ---
    (
        "ind_fa_001",
        "fam_fa_nbfc_sole",
        ("forced_arbitration",),
        "forced_arbitration",
        "All disputes arising under this loan facility shall be referred to the sole arbitration of an "
        "arbitrator unilaterally nominated by the Managing Director of DhanVridhi Finance Ltd., and the "
        "borrower waives recourse to Consumer Disputes Redressal Commissions.",
    ),
    (
        "ind_fa_002",
        "fam_fa_nbfc_sole",
        ("forced_arbitration",),
        "forced_arbitration",
        "The Lender's Head of Legal shall have exclusive authority to appoint a sole arbitrator from the "
        "Lender's internal panel at Mumbai, whose award shall be final, barring any complaint before "
        "civil courts or consumer fora.",
    ),
    (
        "ind_fa_003",
        "fam_fa_lease_chn_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Any tenancy or deposit dispute concerning the Adyar flat shall be decided exclusively by a sole "
        "arbitrator chosen by the Landlord alone, and the Tenant expressly waives the right to approach "
        "the Rent Authority or Rent Court under the TNRRRLT Act.",
    ),
    (
        "ind_fa_004",
        "fam_fa_lease_chn_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "The Tenant shall have no objection if the sole arbitrator appointed unilaterally by the Lessor "
        "is the Lessor's retained advocate or property manager, and waives all statutory rent-court "
        "remedies.",
    ),
    (
        "ind_fa_005",
        "fam_fa_edtech_seat",
        ("forced_arbitration",),
        "forced_arbitration",
        "Every student refund claim shall be resolved strictly through binding private arbitration in "
        "Gurugram before a sole arbitrator selected exclusively by VidyaPeak's Board, with the student "
        "bearing 100% of advance arbitral fees and waiving District Consumer Commission rights.",
    ),
    (
        "ind_fa_006",
        "fam_fa_edtech_seat",
        ("forced_arbitration",),
        "forced_arbitration",
        "Enrollment constitutes an absolute bar against filing complaints on the National Consumer "
        "Helpline or e-Daakhil; disputes lie solely before an arbitrator unilaterally designated by "
        "VidyaPeak Pvt. Ltd.",
    ),
    (
        "ind_fa_007",
        "fam_fa_builder_rera",
        ("forced_arbitration",),
        "forced_arbitration",
        "Any delay-compensation claim by the Allottee shall be referred exclusively to a sole arbitrator "
        "appointed by the Promoter's Chairman, and the Allottee waives statutory remedies before RERA "
        "and Consumer Commissions.",
    ),
    (
        "ind_fa_008",
        "fam_fa_builder_rera",
        ("forced_arbitration",),
        "forced_arbitration",
        "The Promoter's Chief Engineer or his nominee shall act as the sole arbitrator in all possession "
        "disputes, and the buyer surrenders any right to challenge such unilateral appointment.",
    ),
    (
        "ind_fa_009",
        "fam_fa_ecom_waiver",
        ("forced_arbitration",),
        "forced_arbitration",
        "By placing an order on ShopKart India, you agree to mandatory individual arbitration before an "
        "arbitrator handpicked solely by ShopKart Legal in Bengaluru and waive all statutory rights to "
        "approach any Consumer Commission.",
    ),
    (
        "ind_fa_010",
        "fam_fa_ecom_waiver",
        ("forced_arbitration",),
        "forced_arbitration",
        "Consumers forfeit group actions and statutory consumer-court complaints; all defective-product "
        "claims must proceed before a sole arbitrator appointed unilaterally by the Company.",
    ),
    (
        "ind_fa_011",
        "fam_fa_hospital_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Any billing or treatment dispute shall be adjudicated solely by a medical arbitrator nominated "
        "unilaterally by the Hospital Medical Superintendent, excluding Consumer Commission jurisdiction.",
    ),
    (
        "ind_fa_012",
        "fam_fa_telecom_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Tariff and billing grievances shall be referred exclusively to a sole arbitrator appointed by "
        "the Telecom Operator's General Counsel at New Delhi, ousting District Consumer Forums.",
    ),
    (
        "ind_fa_013",
        "fam_fa_gym_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "All personal-injury or membership-fee claims against FlexNation Gym must be submitted to a sole "
        "arbitrator unilaterally appointed by the Franchise Owner, with consumer courts expressly barred.",
    ),
    (
        "ind_fa_014",
        "fam_fa_used_car",
        ("forced_arbitration",),
        "forced_arbitration",
        "Warranty disputes on certified pre-owned vehicles shall be decided solely by an arbitrator "
        "chosen unilaterally by AutoBazaar Motors, and the purchaser waives Consumer Protection Act "
        "proceedings.",
    ),
    (
        "ind_fa_015",
        "fam_fa_pg_hostel_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Disputes between Resident and NestStay Co-Living shall be settled exclusively by a sole "
        "arbitrator appointed at the absolute discretion of NestStay Management in Hyderabad, waiving "
        "rent authorities and consumer courts.",
    ),
    (
        "ind_fa_016",
        "fam_fa_wallet_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Unauthorized-debit claims shall be resolved only through confidential arbitration conducted by "
        "a sole arbitrator unilaterally selected by QuickRupee Technologies, barring banking ombudsman "
        "or consumer forum filings.",
    ),
    (
        "ind_fa_017",
        "fam_fa_insure_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Claim-repudiation disputes shall be referred to a sole arbitrator appointed exclusively by the "
        "Insurer's Claims Director, and the policyholder waives access to Consumer Commissions.",
    ),
    (
        "ind_fa_018",
        "fam_fa_wedding_venue",
        ("forced_arbitration",),
        "forced_arbitration",
        "Catering or cancellation disputes at Royal Mandapam shall be decided by a sole arbitrator "
        "unilaterally nominated by the Venue Proprietor, with full arbitral deposit paid upfront by the "
        "client and consumer courts excluded.",
    ),
    (
        "ind_fa_019",
        "fam_fa_packers_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Transit-damage claims against BharatShift Relocations lie exclusively before a sole arbitrator "
        "appointed unilaterally by our Hisar head office, waiving consumer forum jurisdiction at the "
        "customer's city.",
    ),
    (
        "ind_fa_020",
        "fam_fa_solar_rooftop",
        ("forced_arbitration",),
        "forced_arbitration",
        "SuryaGrid Rooftop contracts mandate binding arbitration before an officer or nominee appointed "
        "solely by SuryaGrid's Managing Partner, barring District Consumer Commission complaints.",
    ),
    (
        "ind_fa_021",
        "fam_fa_broker_wealth",
        ("forced_arbitration",),
        "forced_arbitration",
        "Advisory-fee disputes shall be adjudicated exclusively by a sole arbitrator designated "
        "unilaterally by Nivesh Craft Advisors in Ahmedabad, and the client waives statutory consumer "
        "redress.",
    ),
    (
        "ind_fa_022",
        "fam_fa_interior_firm",
        ("forced_arbitration",),
        "forced_arbitration",
        "Homeowner quality or delay claims against UrbanWood Interiors shall be decided solely by an "
        "arbitrator unilaterally appointed by UrbanWood's CEO, ousting Consumer Commission jurisdiction.",
    ),
    (
        "ind_fa_023",
        "fam_fa_travel_pkg",
        ("forced_arbitration",),
        "forced_arbitration",
        "Tour-cancellation grievances shall be referred strictly to a sole arbitrator handpicked by "
        "SafarWorld Holidays Pvt. Ltd. in Kolkata, and travellers waive all e-Daakhil consumer claims.",
    ),
    (
        "ind_fa_024",
        "fam_fa_appliance_amc",
        ("forced_arbitration",),
        "forced_arbitration",
        "AMC repair disputes shall be heard exclusively by a sole arbitrator appointed unilaterally by "
        "CoolCare Appliances Ltd., and customers waive recourse to statutory consumer fora.",
    ),
    (
        "ind_fa_025",
        "fam_fa_cowork_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Any disagreement under this desk license shall be resolved solely by an arbitrator unilaterally "
        "nominated by the Licensor's Director at Pune, excluding civil and consumer courts.",
    ),
    (
        "ind_fa_026",
        "fam_fa_coaching_kota",
        ("forced_arbitration",),
        "forced_arbitration",
        "Parents and students agree that fee disputes shall be decided solely by an arbitrator appointed "
        "unilaterally by Lakshya IIT Academy's Chairman at Kota, waiving Consumer Protection Act "
        "remedies.",
    ),
    (
        "ind_fa_027",
        "fam_fa_cloud_kitchen",
        ("forced_arbitration",),
        "forced_arbitration",
        "Customer food-safety or refund claims on TiffinExpress are subject exclusively to binding "
        "arbitration by a sole arbitrator chosen by TiffinExpress Legal, barring consumer court filings.",
    ),
    (
        "ind_fa_028",
        "fam_fa_fertility_pkg",
        ("forced_arbitration",),
        "forced_arbitration",
        "Package-fee disputes at NovaLife Clinic shall be referred to a sole arbitrator unilaterally "
        "appointed by the Clinic Trust Board, and patients waive statutory consumer forum access.",
    ),
    (
        "ind_fa_029",
        "fam_fa_ev_lease_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Battery-subscription disputes shall be settled exclusively before a sole arbitrator nominated "
        "unilaterally by GreenWheel Mobility Pvt. Ltd., ousting all Consumer Commissions.",
    ),
    (
        "ind_fa_030",
        "fam_fa_furniture_rent",
        ("forced_arbitration",),
        "forced_arbitration",
        "Damage-assessment disputes on rented appliances shall be decided finally by a sole arbitrator "
        "appointed unilaterally by CasaRent India's Legal Head, waiving consumer-court jurisdiction.",
    ),

    # --- 4. HIDDEN / NON-REFUNDABLE DEPOSITS & PUNITIVE FORFEITURES ---
    (
        "ind_hd_001",
        "fam_hd_lease_chn_paint",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Upon vacating the Velachery residential flat, the Landlord shall deduct a mandatory flat sum "
        "equivalent to two months' rent (Rs. 44,000) from the security deposit towards repainting, acid-"
        "washing, and deep cleaning irrespective of actual condition or wear and tear.",
    ),
    (
        "ind_hd_002",
        "fam_hd_lease_chn_paint",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Out of the INR 1,50,000 interest-free security deposit for the Anna Nagar premises, Rs. 35,000 "
        "is strictly non-refundable and automatically forfeited towards standard flat refurbishment even "
        "if no damage occurs.",
    ),
    (
        "ind_hd_003",
        "fam_hd_lease_blr_month",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "At lease termination in Whitefield, one full month's rent of INR 38,000 shall be compulsorily "
        "withheld from the Tenant's 10-month security deposit for painting and polishing regardless of "
        "occupancy duration or actual damage.",
    ),
    (
        "ind_hd_004",
        "fam_hd_lease_blr_month",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "If the Lessee vacates the HSR Layout apartment even one week prior to the 11-month lock-in, "
        "100% of the Rs. 2,00,000 security deposit stands forfeited unconditionally without proof of "
        "loss.",
    ),
    (
        "ind_hd_005",
        "fam_hd_lease_mum_lock",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Under this Andheri West Leave and License Agreement, early surrender by the Licensee for any "
        "reason including job transfer results in total forfeiture of the INR 1,80,000 security deposit "
        "in addition to notice-period rent.",
    ),
    (
        "ind_hd_006",
        "fam_hd_lease_mum_lock",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "A non-refundable society move-out and flat restoration levy of Rs. 25,000 shall be deducted "
        "from the Licensee's security deposit at exit without requiring contractor bills.",
    ),
    (
        "ind_hd_007",
        "fam_hd_lease_del_pg",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Of the Rs. 30,000 security deposit paid at check-in to MetroNest PG in Laxmi Nagar, Rs. 15,000 "
        "is designated as a non-refundable maintenance and mattress-sanitization deduction.",
    ),
    (
        "ind_hd_008",
        "fam_hd_lease_del_pg",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Late rent payment by more than 3 days entitles the PG Operator to forfeit the entire security "
        "deposit of INR 30,000 immediately as a fixed penalty.",
    ),
    (
        "ind_hd_009",
        "fam_hd_coaching_fee",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "The Rs. 25,000 caution deposit and Rs. 1,10,000 lump-sum classroom fee paid to ShikshaShastra "
        "JEE Institute are 100% non-refundable even if the student withdraws before batch commencement.",
    ),
    (
        "ind_hd_010",
        "fam_hd_coaching_fee",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "No refund of security deposit or seat-blocking fee (INR 40,000) shall be entertained under any "
        "circumstance, including medical emergency or course cancellation.",
    ),
    (
        "ind_hd_011",
        "fam_hd_lease_hyd_wear",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Upon handover of the Gachibowli flat, the Owner will deduct a fixed Rs. 28,000 refurbishment "
        "and pest-control charge from the caution deposit irrespective of actual wear.",
    ),
    (
        "ind_hd_012",
        "fam_hd_lease_pune_ded",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "The Licensor in Baner shall retain 25% of the INR 1,00,000 security deposit as a mandatory "
        "depreciation and repainting levy upon expiry of the 11-month term without producing receipts.",
    ),
    (
        "ind_hd_013",
        "fam_hd_wedding_adv",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "The booking security deposit of Rs. 2,50,000 paid for Kalyana Mahal is strictly non-refundable "
        "and forfeited in full even if cancellation is notified 9 months prior and the hall is re-booked.",
    ),
    (
        "ind_hd_014",
        "fam_hd_hospital_dep",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Out of the Rs. 50,000 admission deposit, an administrative registration and consumable surcharge "
        "of Rs. 12,500 is non-refundable even if the planned procedure is cancelled prior to admission.",
    ),
    (
        "ind_hd_015",
        "fam_hd_car_booking",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Vehicle booking deposits of INR 51,000 with MetroWheels Dealership are completely non-refundable "
        "upon customer cancellation, even where delivery timelines are extended by the manufacturer.",
    ),
    (
        "ind_hd_016",
        "fam_hd_school_caution",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "The INR 35,000 admission caution deposit shall stand forfeited in entirety unless the parent "
        "provides 6 months' advance transfer notice and surrenders original fee receipts.",
    ),
    (
        "ind_hd_017",
        "fam_hd_cowork_sec",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "At exit from DeskHive BKC, a mandatory Rs. 18,000 cabin restoration and IT de-provisioning fee "
        "is deducted automatically from the security deposit regardless of cabin condition.",
    ),
    (
        "ind_hd_018",
        "fam_hd_furn_deposit",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "HomeRentals deducts a flat 30% upholstery refurbishment charge from your INR 20,000 appliance "
        "security deposit at return, even for normal household wear and tear.",
    ),
    (
        "ind_hd_019",
        "fam_hd_club_member",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "The Rs. 75,000 refundable club security deposit shall be forfeited 100% if the member misses "
        "annual renewal by more than 15 days.",
    ),
    (
        "ind_hd_020",
        "fam_hd_isp_router_dep",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "FiberMax retains Rs. 2,000 out of the Rs. 3,000 ONT security deposit as a non-refundable "
        "testing and restocking deduction even when the router is returned undamaged in original box.",
    ),
    (
        "ind_hd_021",
        "fam_hd_builder_token",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "The INR 5,00,000 expression-of-interest token deposit is strictly non-refundable and forfeited "
        "in full if the homebuyer declines the builder's unilateral floor-plan revision.",
    ),
    (
        "ind_hd_022",
        "fam_hd_ev_battery_dep",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Upon ending your e-scooter lease, Rs. 8,500 of the Rs. 15,000 battery caution deposit is "
        "automatically deducted as a flat battery-health recalibration fee without diagnostic proof.",
    ),
    (
        "ind_hd_023",
        "fam_hd_catering_dep",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "100% of the Rs. 80,000 catering security advance is non-refundable upon date postponement, "
        "irrespective of whether raw materials were procured.",
    ),
    (
        "ind_hd_024",
        "fam_hd_saas_onboard",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "The INR 45,000 implementation security deposit collected by PayLedger India is non-refundable "
        "and forfeited in full even if PayLedger fails to complete GST integration.",
    ),
    (
        "ind_hd_025",
        "fam_hd_lease_chn_ac",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "In this Mylapore residential tenancy, the Lessor shall deduct a fixed Rs. 22,000 AC-servicing, "
        "plumbing, and whitewashing levy from the advance deposit at vacating regardless of actual "
        "condition.",
    ),
    (
        "ind_hd_026",
        "fam_hd_hostel_mess",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Students vacating Kaveri Hostel after final exams forfeit Rs. 9,000 of their Rs. 15,000 caution "
        "money towards mandatory room repainting and common-area depreciation.",
    ),
    (
        "ind_hd_027",
        "fam_hd_matrimony_dep",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Elite Rishta's INR 60,000 relationship-manager deposit is non-refundable under all circumstances "
        "even if zero verified introductions are arranged within the first quarter.",
    ),
    (
        "ind_hd_028",
        "fam_hd_gym_locker_dep",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Biometric card and locker security deposits of Rs. 4,000 are forfeited automatically if not "
        "claimed in person on the exact date membership expires.",
    ),
    (
        "ind_hd_029",
        "fam_hd_lease_kol_ded",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "When vacating the Salt Lake Sector V apartment, one month's rent (Rs. 26,000) shall be deducted "
        "automatically from the security deposit as a flat restoration fee regardless of upkeep.",
    ),
    (
        "ind_hd_030",
        "fam_hd_interior_token",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Design-booking deposits of INR 75,000 paid to CraftHome Studio are 100% non-refundable even if "
        "the studio increases the final BOQ estimate by more than 40%.",
    ),

    # --- 5. MULTI-LABEL INDIAN PREDATORY CLAUSES ---
    (
        "ind_ml_001",
        "fam_ml_gym_combo",
        ("auto_renewal_trap", "hidden_non_refundable_deposit"),
        "multi_label",
        "Your 7-day FitRepublic pass auto-renews at INR 2,999/month via UPI AutoPay without advance SMS "
        "notice unless cancelled by Speed Post 30 days prior, and your INR 5,000 joining deposit is "
        "strictly non-refundable.",
    ),
    (
        "ind_ml_002",
        "fam_ml_lease_combo",
        ("forced_arbitration", "hidden_non_refundable_deposit"),
        "multi_label",
        "At exit from the T. Nagar flat, Rs. 40,000 shall be deducted automatically from the security "
        "deposit for painting irrespective of wear, and any dispute shall be decided solely by an "
        "arbitrator unilaterally appointed by the Landlord, waiving TNRRRLT Rent Court jurisdiction.",
    ),
    (
        "ind_ml_003",
        "fam_ml_fintech_combo",
        ("auto_renewal_trap", "data_selling"),
        "multi_label",
        "Activating RupeeBoost Credit Plus triggers recurring quarterly NACH debits of Rs. 1,299 without "
        "prior alert and grants us irrevocable permission to sell your KYC and UPI transaction history "
        "to third-party loan brokers and advertisers.",
    ),
    (
        "ind_ml_004",
        "fam_ml_edtech_combo",
        ("forced_arbitration", "hidden_non_refundable_deposit"),
        "multi_label",
        "The INR 50,000 seat-security deposit at toppers' batch enrollment is 100% non-refundable under "
        "all circumstances, and refund claims lie exclusively before a sole arbitrator unilaterally "
        "nominated by the Institute Director, barring Consumer Commissions.",
    ),
    (
        "ind_ml_005",
        "fam_ml_superapp_combo",
        ("data_selling", "forced_arbitration"),
        "multi_label",
        "Users authorize QuickBazaar to sell location and purchase telemetry to commercial data brokers, "
        "and any privacy grievance must be resolved solely before an arbitrator unilaterally appointed "
        "by QuickBazaar's Board, waiving statutory fora.",
    ),
    (
        "ind_ml_006",
        "fam_ml_cowork_combo",
        ("auto_renewal_trap", "forced_arbitration", "hidden_non_refundable_deposit"),
        "multi_label",
        "DeskSpace memberships auto-renew annually via e-NACH unless physical notice is couriered 60 "
        "days prior, deduct a flat Rs. 20,000 cabin repainting fee from the deposit regardless of damage, "
        "and refer all disputes to a sole arbitrator chosen unilaterally by DeskSpace.",
    ),
    # --- 6. ADDITIONAL REGIONAL & SECTORAL INDIAN PREDATORY CLAUSES ---
    (
        "ind_fa_031",
        "fam_fa_microfin_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Any dispute regarding EMI bounce charges shall be referred solely to an arbitrator appointed "
        "unilaterally by GraminCrest Microfinance Ltd. at Nagpur, excluding District Consumer Commissions.",
    ),
    (
        "ind_fa_032",
        "fam_fa_goldloan_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Pledged-jewellery auction disputes shall be adjudicated exclusively by a sole arbitrator "
        "nominated unilaterally by SwarnaNidhi Finance's Managing Director, and the borrower waives "
        "consumer forum jurisdiction.",
    ),
    (
        "ind_fa_033",
        "fam_fa_chitfund_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Subscriber prize-money claims shall be settled exclusively by a sole arbitrator handpicked by "
        "the Foreman's Corporate Office, barring complaints before Consumer Disputes Redressal Commissions.",
    ),
    (
        "ind_fa_034",
        "fam_fa_broadband_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Service-outage or billing disputes under this fiber plan lie solely before an arbitrator "
        "appointed unilaterally by NetWave Infocomm's Legal Officer in Noida, ousting consumer courts.",
    ),
    (
        "ind_fa_035",
        "fam_fa_matrimony_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "All refund or profile-verification grievances on BandhanSetu shall be decided exclusively by a "
        "sole arbitrator unilaterally designated by BandhanSetu Management, waiving e-Daakhil remedies.",
    ),
    (
        "ind_fa_036",
        "fam_fa_diagnostic_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Report-accuracy or billing claims against PathoCare Labs must be submitted to a sole arbitrator "
        "appointed unilaterally by PathoCare's Board in Gurugram, excluding Consumer Commissions.",
    ),
    (
        "ind_fa_037",
        "fam_fa_airline_voucher",
        ("forced_arbitration",),
        "forced_arbitration",
        "Baggage-loss and flight-cancellation claims shall be resolved solely through binding private "
        "arbitration before an arbitrator nominated unilaterally by VayuJet Airways, barring consumer fora.",
    ),
    (
        "ind_fa_038",
        "fam_fa_logistics_courier",
        ("forced_arbitration",),
        "forced_arbitration",
        "Parcel-loss disputes against RapidDak Express shall be referred exclusively to a sole "
        "arbitrator chosen unilaterally by RapidDak's Director in Bhiwandi, waiving consumer-court access.",
    ),
    (
        "ind_fa_039",
        "fam_fa_dental_aligner",
        ("forced_arbitration",),
        "forced_arbitration",
        "Treatment-outcome or EMI refund claims on SmileCraft Aligners shall be decided solely by an "
        "arbitrator unilaterally appointed by SmileCraft Pvt. Ltd., barring District Consumer Forums.",
    ),
    (
        "ind_fa_040",
        "fam_fa_club_resort",
        ("forced_arbitration",),
        "forced_arbitration",
        "Timeshare holiday-membership disputes shall be adjudicated exclusively in Chennai by a sole "
        "arbitrator unilaterally nominated by AzurePalm Resorts Ltd., and members waive Consumer "
        "Protection Act proceedings.",
    ),
    (
        "ind_fa_041",
        "fam_fa_skill_bootcamp",
        ("forced_arbitration",),
        "forced_arbitration",
        "Income-share agreement disputes shall be heard solely by an arbitrator unilaterally selected by "
        "CodeForge Bootcamp's Founders in Bengaluru, waiving all statutory consumer and labour remedies.",
    ),
    (
        "ind_fa_042",
        "fam_fa_lease_gur_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Any disagreement over DLF Phase-3 apartment maintenance or security deposit deductions shall be "
        "settled solely by an arbitrator unilaterally appointed by the Landlord, barring Rent Authorities.",
    ),
    (
        "ind_fa_043",
        "fam_fa_astro_arb",
        ("forced_arbitration",),
        "forced_arbitration",
        "Gemstone-purchase and consultation claims on RashiRatna shall be referred exclusively to a sole "
        "arbitrator appointed unilaterally by the Proprietor in Jaipur, ousting Consumer Commissions.",
    ),
    (
        "ind_fa_044",
        "fam_fa_homecare_nurse",
        ("forced_arbitration",),
        "forced_arbitration",
        "Elder-care deposit and service grievances shall be decided solely by an arbitrator nominated "
        "unilaterally by SevaHome Healthcare's Managing Trustee, excluding statutory consumer fora.",
    ),
    (
        "ind_fa_045",
        "fam_fa_ticketing_event",
        ("forced_arbitration",),
        "forced_arbitration",
        "Concert-postponement refund disputes on StagePass India lie exclusively before a sole arbitrator "
        "unilaterally appointed by StagePass Media in Mumbai, waiving e-Daakhil consumer petitions.",
    ),
    (
        "ind_hd_031",
        "fam_hd_lease_noi_paint",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Upon vacating the Sector 62 Noida apartment, Rs. 32,000 shall be compulsorily deducted from the "
        "Tenant's security deposit towards plastic-emulsion repainting and chimney cleaning regardless "
        "of actual wear.",
    ),
    (
        "ind_hd_032",
        "fam_hd_lease_chn_omr",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "In this Sholinganallur OMR tenancy, the Landlord shall retain one month's rent (INR 30,000) out "
        "of the advance deposit as a flat non-refundable painting and sanitization charge upon exit.",
    ),
    (
        "ind_hd_033",
        "fam_hd_timeshare_fee",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "The INR 95,000 vacation-club onboarding deposit paid at presentation is 100% non-refundable "
        "even if the member cancels in writing within 24 hours of signing.",
    ),
    (
        "ind_hd_034",
        "fam_hd_preschool_dep",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "LittleSteps Preschool retains 100% of the Rs. 20,000 admission caution deposit if a child is "
        "withdrawn mid-year due to parental transfer.",
    ),
    (
        "ind_hd_035",
        "fam_hd_eldercare_dep",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Out of the Rs. 60,000 attendant-placement security deposit, Rs. 20,000 is non-refundable "
        "towards verification and onboarding overheads irrespective of service duration.",
    ),
    (
        "ind_hd_036",
        "fam_hd_solar_booking",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "The Rs. 30,000 rooftop-solar survey and booking deposit stands completely forfeited if DISCOM "
        "sanction takes longer than 60 days and the customer cancels.",
    ),
    (
        "ind_hd_037",
        "fam_hd_aligner_kit",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Once a 3D intra-oral scan is booked, the INR 25,000 SmileCraft advance deposit becomes strictly "
        "non-refundable even if the orthodontist deems the patient clinically ineligible.",
    ),
    (
        "ind_hd_038",
        "fam_hd_lease_blr_jayanagar",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "At termination of the Jayanagar residential lease, the Lessor shall deduct a mandatory fixed "
        "sum of INR 45,000 from the security deposit for wood-polishing and painting without bills.",
    ),
    (
        "ind_hd_039",
        "fam_hd_driving_school",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Simulator and learner-slot deposits of Rs. 6,500 at MetroDrive Academy are strictly non-"
        "refundable and forfeited in full if rescheduling is requested.",
    ),
    (
        "ind_hd_040",
        "fam_hd_cloud_pos_dep",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "Restaurant merchants returning the RasoiPOS terminal forfeit Rs. 7,500 of their Rs. 12,000 "
        "hardware security deposit as a mandatory refurbishment deduction regardless of condition.",
    ),
    (
        "ind_hd_041",
        "fam_hd_pg_bengaluru",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "StayHub Bellandur deducts a compulsory non-refundable exit charge of Rs. 8,000 from every "
        "resident's Rs. 20,000 caution deposit towards room whitewashing and linen replacement.",
    ),
    (
        "ind_hd_042",
        "fam_hd_study_abroad",
        ("hidden_non_refundable_deposit",),
        "hidden_non_refundable_deposit",
        "The INR 85,000 university-application retainer deposit paid to GlobalGrad Overseas is 100% non-"
        "refundable even if visa rejection occurs through no fault of the student.",
    ),
    (
        "ind_ds_026",
        "fam_ds_chemist_bill",
        ("data_selling",),
        "data_selling",
        "Providing your mobile number for digital pharmacy bills at MedQuick authorizes us to sell your "
        "prescription history and contact details to wellness telemarketers and insurance brokers.",
    ),
    (
        "ind_ds_027",
        "fam_ds_society_gate",
        ("data_selling",),
        "data_selling",
        "Using GateMitra for apartment visitor approvals grants us a commercial license to sell resident "
        "flat-ownership data, vehicle numbers, and domestic-help logs to consumer lead brokers.",
    ),
    (
        "ind_ds_028",
        "fam_ds_upi_khata",
        ("data_selling",),
        "data_selling",
        "DukaanLedger may sell and rent merchant customer-credit lists, debtor phone numbers, and daily "
        "cashflow summaries to third-party recovery agencies and NBFC marketing brokers.",
    ),
    (
        "ind_ds_029",
        "fam_ds_exam_proctor",
        ("data_selling",),
        "data_selling",
        "ProctorView retains candidate webcam snapshots, Aadhaar details, and exam scores to commercially "
        "license and sell graduate recruitment lead packs to third-party placement agencies.",
    ),
    (
        "ind_ds_030",
        "fam_ds_salon_loyalty",
        ("data_selling",),
        "data_selling",
        "Enrolling in GlowLounge Rewards permits us to trade and sell customer mobile numbers, skin-care "
        "profiles, and spend tiers to cosmetic advertisers and external data brokers.",
    ),
]
