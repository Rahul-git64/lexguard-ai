"""Batch 7: noise_ocr (54 = 18 INVx3) and multi_label (46 = 6 DIR pairs, 6 INVx3, 16 MFT)."""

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
    # Category 13: noise_ocr — 54 items (18 INV groups x 3 items = 54)
    # Each group contains 1 clean base clause + 2 OCR/ALL-CAPS/broken-line/bullet
    # noise variants with identical 4-label vectors.
    # =========================================================================
    cat13 = "noise_ocr"

    items += make_inv_group(
        cat13, "ocr_g01", 3, L(AR),
        "Clean + OCR character noise + ALL-CAPS broken-line scan of a silent UPI AutoPay trap.",
        [
            "After your 7-day ₹9 trial, ₹2,399 is debited annually via UPI AutoPay without "
            "24-hour advance SMS notice, and cancellation requires registered post.",
            "After your 7-day Rs.9 tria1, Rs.2,399 is deb1ted annua1ly v1a UP1 AutoPay w1thout "
            "24-hour advance SMS not1ce, and cance11ation requ1res reg1stered post.",
            "AFTER YOUR 7-DAY ₹9 TRIAL,\n₹2,399 IS DEBITED ANNUALLY VIA UPI AUTOPAY\n"
            "WITHOUT 24-HOUR ADVANCE SMS NOTICE, AND\nCANCELLATION REQUIRES REGISTERED POST.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g02", 3, L(AR),
        "Clean + broken-bullet + OCR scan of a 45-day notice + branch-visit renewal trap.",
        [
            "Monthly gym memberships enrolled on our mobile app renew via e-NACH unless the "
            "member submits a signed cancellation slip in person 45 days before billing.",
            "• Monthly gym memberships enrolled on our\n  mobile app renew via e-NACH\n"
            "• Unless member submits signed cancellation\n  slip in person 45 days before billing.",
            "Month1y gym membersh1ps enro11ed on our mobi1e app renew via e-NACH un1ess the "
            "member subm1ts a s1gned cance1lation s1ip in person 45 days before bi11ing.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g03", 3, L(AR),
        "Clean + ALL CAPS + hyphen-split line-wrap of unannounced renewal price escalation.",
        [
            "Annual cloud-backup subscriptions auto-debit 25 days ahead of expiry at revised "
            "catalogue rates up to 50% higher, with pre-transaction alerts disabled.",
            "ANNUAL CLOUD-BACKUP SUBSCRIPTIONS AUTO-DEBIT 25 DAYS AHEAD OF EXPIRY AT REVISED "
            "CATALOGUE RATES UP TO 50% HIGHER, WITH PRE-TRANSACTION ALERTS DISABLED.",
            "Annua1 cloud-backup subscr-\niptions auto-debit 25 days ahead of exp-\niry at "
            "revised cata1ogue rates up to 50% h1gher, w1th pre-transact1on a1erts d1sabled.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g04", 3, L(DS),
        "Clean + OCR noise + ALL-CAPS line-break of bundled credit-lead selling.",
        [
            "Creating a free expense tracker account grants irrevocable consent to sell your "
            "PAN, salary credit alerts, and phone number to third-party loan brokers.",
            "Creat1ng a free expense tracker account grants 1rrevocab1e consent to se11 your "
            "PAN, sa1ary cred1t a1erts, and phone number to th1rd-party 1oan brokers.",
            "CREATING A FREE EXPENSE TRACKER ACCOUNT\nGRANTS IRREVOCABLE CONSENT TO SELL YOUR\n"
            "PAN, SALARY CREDIT ALERTS, AND PHONE NUMBER\nTO THIRD-PARTY LOAN BROKERS.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g05", 3, L(DS),
        "Clean + bullet-fragment + OCR typo variant of euphemistic ad-exchange licensing.",
        [
            "We license household Wi-Fi location coordinates and smart-TV viewing schedules "
            "to programmatic advertising exchanges for cross-device monetisation.",
            "1) We license household Wi-Fi location\n   coordinates & smart-TV viewing schedules\n"
            "2) Recipient: programmatic advertising exchanges\n   for cross-device monetisation.",
            "We 1icense househo1d Wi-F1 1ocation coord1nates and smart-TV v1ewing schedu1es "
            "to programmat1c advert1sing exchanges for cross-dev1ce monet1sation.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g06", 3, L(DS),
        "Clean + ALL CAPS + scanned-table spacing noise of pre-ticked affiliate data sharing.",
        [
            "Unless you post a notarised opt-out letter, your prescription refill list is "
            "shared weekly with commercial wellness sponsors who compensate our pharmacy app.",
            "UNLESS YOU POST A NOTARISED OPT-OUT LETTER, YOUR PRESCRIPTION REFILL LIST IS "
            "SHARED WEEKLY WITH COMMERCIAL WELLNESS SPONSORS WHO COMPENSATE OUR PHARMACY APP.",
            "Un1ess  you  post  a  notar1sed  opt-out  1etter,  your  prescr1ption  refi11\n"
            "1ist  is  shared  week1y  w1th  commerc1al  we1lness  sponsors  who  compensate  us.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g07", 3, L(FA),
        "Clean + stamp-paper OCR noise + ALL-CAPS wrap of unilateral arbitrator + forum waiver.",
        [
            "Every dispute under this Borrower Agreement shall be settled solely by an "
            "arbitrator unilaterally appointed by the Lender's Legal Head, barring Consumer Courts.",
            "Every d1spute under th1s Borrower Agreement sha11 be sett1ed so1ely by an "
            "arb1trator uni1atera1ly appo1nted by the Lender's Lega1 Head, barr1ng Consumer Courts.",
            "EVERY DISPUTE UNDER THIS BORROWER AGREEMENT\nSHALL BE SETTLED SOLELY BY AN ARBITRATOR\n"
            "UNILATERALLY APPOINTED BY THE LENDER'S LEGAL HEAD,\nBARRING CONSUMER COURTS.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g08", 3, L(FA),
        "Clean + numbered clause fragment + OCR scan of landlord nominee ousting Rent Court.",
        [
            "Tenancy disputes over deposit deductions are excluded from the Rent Authority "
            "and decided finally by a sole arbitrator named by the Landlord.",
            "CL. 19(b) -- Tenancy disputes over deposit\ndeductions: EXCLUDED from Rent Authority;\n"
            "decided finally by sole arbitrator named by Landlord.",
            "Tenancy d1sputes over depos1t deduct1ons are exc1uded from the Rent Author1ty "
            "and dec1ded fina11y by a so1e arb1trator named by the Land1ord.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g09", 3, L(FA),
        "Clean + ALL CAPS + OCR typo scan of closed 3-person company roster arbitration.",
        [
            "Subscribers must choose their sole arbitrator exclusively from three retired "
            "consultants empanelled by the Company's Managing Director.",
            "SUBSCRIBERS MUST CHOOSE THEIR SOLE ARBITRATOR EXCLUSIVELY FROM THREE RETIRED "
            "CONSULTANTS EMPANELLED BY THE COMPANY'S MANAGING DIRECTOR.",
            "Subscr1bers must choose the1r so1e arb1trator exc1usively from three ret1red "
            "consu1tants empane11ed by the Company's Manag1ng D1rector.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g10", 3, L(HD),
        "Clean + stamp-paper lease OCR + ALL-CAPS broken lines of flat 1-month painting cut.",
        [
            "At handover, the Lessor shall mandatorily deduct one full month's rent of "
            "₹28,000 from the security deposit towards standard repainting irrespective of wear.",
            "At handover, the Lessor sha11 mandator1ly deduct one fu11 month's rent of "
            "Rs.28,O0O from the secur1ty depos1t towards standard repa1nting 1rrespect1ve of wear.",
            "AT HANDOVER, THE LESSOR SHALL MANDATORILY\nDEDUCT ONE FULL MONTH'S RENT OF ₹28,000\n"
            "FROM THE SECURITY DEPOSIT TOWARDS STANDARD\nREPAINTING IRRESPECTIVE OF WEAR.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g11", 3, L(HD),
        "Clean + bullet list + OCR scan of 100% lock-in security deposit confiscation.",
        [
            "Vacating the co-living room during the 11-month lock-in period triggers 100% "
            "forfeiture of your ₹60,000 refundable caution deposit without exception.",
            "* Lock-in Period: 11 months\n* Early vacating consequence: 100% forfeiture of\n"
            "  ₹60,000 refundable caution deposit without exception.",
            "Vacat1ng the co-1iving room dur1ng the 11-month 1ock-in per1od tr1ggers 1OO% "
            "forfe1ture of your Rs.6O,OOO refundab1e caut1on depos1t w1thout except1on.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g12", 3, L(HD),
        "Clean + ALL CAPS + OCR scan of disguised non-refundable portion of caution money.",
        [
            "Out of the ₹45,000 student hostel caution deposit, ₹15,000 is permanently "
            "retained as a non-refundable infrastructure upkeep component.",
            "OUT OF THE ₹45,000 STUDENT HOSTEL CAUTION DEPOSIT, ₹15,000 IS PERMANENTLY "
            "RETAINED AS A NON-REFUNDABLE INFRASTRUCTURE UPKEEP COMPONENT.",
            "Out of the Rs.45,OOO student hoste1 caut1on depos1t, Rs.15,OOO 1s permanent1y "
            "reta1ned as a non-refundab1e 1nfrastructure upkeep component.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g13", 3, L(AR, HD),
        "Clean + OCR noise + ALL-CAPS wrap of multi-label auto-debit + deposit forfeiture.",
        [
            "Co-living monthly rent auto-debits via NACH with 1-hour notice and no online "
            "cancel, while ₹20,000 of your security deposit is deducted flat for painting.",
            "Co-1iving month1y rent auto-deb1ts v1a NACH w1th 1-hour not1ce and no on1ine "
            "cance1, whi1e Rs.2O,OOO of your secur1ty depos1t 1s deducted f1at for pa1nting.",
            "CO-LIVING MONTHLY RENT AUTO-DEBITS VIA NACH\nWITH 1-HOUR NOTICE AND NO ONLINE CANCEL,\n"
            "WHILE ₹20,000 OF YOUR SECURITY DEPOSIT IS\nDEDUCTED FLAT FOR PAINTING.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g14", 3, FAIR,
        "Clean + OCR scan + ALL-CAPS broken-line variant of a fair 24h UPI AutoPay clause.",
        [
            "We send a 24-hour advance SMS reminder with a one-click cancel link before every "
            "UPI AutoPay renewal, and you may cancel anytime in Account Settings.",
            "We send a 24-hour advance SMS rem1nder w1th a one-c1ick cance1 1ink before every "
            "UP1 AutoPay renewa1, and you may cance1 anyt1me 1n Account Sett1ngs.",
            "WE SEND A 24-HOUR ADVANCE SMS REMINDER\nWITH A ONE-CLICK CANCEL LINK BEFORE EVERY\n"
            "UPI AUTOPAY RENEWAL, AND YOU MAY CANCEL\nANYTIME IN ACCOUNT SETTINGS.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g15", 3, FAIR,
        "Clean + bulleted lease + OCR scan of a fair receipt-only tenancy deposit clause.",
        [
            "The ₹1,00,000 refundable security deposit is returned within 7 days of key "
            "handover, deducting only unpaid utility bills and receipted non-wear damage.",
            "- Refundable Security Deposit: ₹1,00,000\n- Return timeline: within 7 days of key handover\n"
            "- Permitted offsets: unpaid utility bills & receipted non-wear damage only.",
            "The Rs.1,OO,OOO refundab1e secur1ty depos1t 1s returned w1thin 7 days of key "
            "handover, deduct1ng on1y unpa1d uti1ity b1lls and rece1pted non-wear damage.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g16", 3, FAIR,
        "Clean + ALL CAPS + OCR scan of a fair negated no-data-selling clause.",
        [
            "We never sell, rent, or broker your personal records to third-party advertisers "
            "or lead buyers; data goes solely to encrypted payment processors.",
            "WE NEVER SELL, RENT, OR BROKER YOUR PERSONAL RECORDS TO THIRD-PARTY ADVERTISERS "
            "OR LEAD BUYERS; DATA GOES SOLELY TO ENCRYPTED PAYMENT PROCESSORS.",
            "We never se11, rent, or broker your persona1 records to th1rd-party advert1sers "
            "or 1ead buyers; data goes so1ely to encrypted payment processors.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g17", 3, FAIR,
        "Clean + broken-line scan + OCR noise of fair neutral arbitration preserving forums.",
        [
            "Any sole arbitrator shall be mutually appointed by both parties without "
            "restricting the consumer's right to file before a Consumer Commission.",
            "Any sole arbitrator shall be mutually\nappointed by both parties without\n"
            "restricting the consumer's right to\nfile before a Consumer Commission.",
            "Any so1e arb1trator sha11 be mutua11y appo1nted by both part1es w1thout "
            "restr1cting the consumer's r1ght to fi1e before a Consumer Comm1ssion.",
        ],
    )
    items += make_inv_group(
        cat13, "ocr_g18", 3, L(DS, FA),
        "Clean + OCR typo + ALL-CAPS wrap of multi-label data brokering + unilateral arbitrator.",
        [
            "Registering authorises us to sell your KYC profile to partner loan agencies, "
            "and all disputes go solely before an arbitrator named by our Legal Director.",
            "Reg1stering author1ses us to se11 your KYC profi1e to partner 1oan agenc1es, "
            "and a11 d1sputes go so1ely before an arb1trator named by our Lega1 D1rector.",
            "REGISTERING AUTHORISES US TO SELL YOUR KYC\nPROFILE TO PARTNER LOAN AGENCIES, AND ALL\n"
            "DISPUTES GO SOLELY BEFORE AN ARBITRATOR\nNAMED BY OUR LEGAL DIRECTOR.",
        ],
    )

    # =========================================================================
    # Category 14: multi_label — 46 items (6 DIR pairs, 6 INVx3, 16 MFT)
    # =========================================================================
    cat14 = "multi_label"

    items += make_dir_pair(
        cat14, "mul_01", 3,
        "Your 7-day ₹1 fitness trial silently converts into a ₹4,999 annual UPI AutoPay debit "
        "without 24-hour notice, and registration authorises us to sell your health metrics "
        "to third-party supplement marketers.",
        L(AR, DS), "Both silent UPI AutoPay conversion (AR) and selling health metrics (DS).",
        "Your 7-day ₹1 fitness trial expires unless you opt in with 24-hour SMS alerts, while "
        "registration still authorises us to sell your health metrics to supplement marketers.",
        L(DS), "Minimal edit fixes trial renewal to fair opt-in + 24h alert, leaving only DS=1.",
    )
    items += make_dir_pair(
        cat14, "mul_02", 3,
        "At lease end, one full month's rent is compulsorily deducted from the security "
        "deposit for painting, and any deposit dispute shall be decided solely by an "
        "arbitrator appointed by the Landlord, barring the Rent Authority.",
        L(FA, HD), "Mandatory flat 1-month painting cut (HD) + Landlord-appointed arbitrator (FA).",
        "At lease end, deductions apply only to receipted damage beyond fair wear, while any "
        "deposit dispute shall still be decided solely by an arbitrator appointed by the "
        "Landlord, barring the Rent Authority.",
        L(FA), "Minimal edit fixes deposit deduction to fair receipts, leaving only FA=1.",
    )
    items += make_dir_pair(
        cat14, "mul_03", 3,
        "Monthly SaaS seats renew automatically at +35% rates without pre-debit alert unless "
        "cancelled by speed post 45 days ahead, and billing disputes go exclusively before "
        "a sole arbitrator nominated by our CFO.",
        L(AR, FA), "Silent +35% escalation + postal cancel (AR) paired with CFO-nominated arbitrator (FA).",
        "Monthly SaaS seats send a 24-hour SMS reminder and cancel in one click online, and "
        "billing disputes may be taken before Consumer Commissions or mutually agreed mediation.",
        FAIR, "Minimal edits flip both recurring billing and dispute resolution to completely fair.",
    )
    items += make_dir_pair(
        cat14, "mul_04", 3,
        "Joining our co-living hostel bundles irrevocable consent to sell your phone number "
        "to credit-card DSAs and imposes 100% forfeiture of your ₹50,000 caution deposit "
        "upon leaving within 11 months.",
        L(DS, HD), "Bundled DSA phone selling (DS) + 100% caution deposit forfeiture (HD).",
        "Joining our co-living hostel keeps your phone number strictly private from DSAs, "
        "while still imposing 100% forfeiture of your ₹50,000 caution deposit upon leaving "
        "within 11 months.",
        L(HD), "Minimal edit removes DSA selling, isolating deposit forfeiture (HD=1).",
    )
    items += make_dir_pair(
        cat14, "mul_05", 3,
        "Free horoscope users are enrolled silently onto a ₹599/month NACH mandate without "
        "advance SMS, have their contact lists sold to loan telemarketers, and must arbitrate "
        "solely before the Founder's legal retainer.",
        L(AR, DS, FA), "Three-way trap: silent NACH (AR) + contact selling (DS) + Founder retainer (FA).",
        "Free horoscope users pay ₹0 with zero NACH mandates, keep contact lists strictly "
        "unshared, and retain full statutory Consumer Commission access.",
        FAIR, "Clean counterpart eliminating all three traps.",
    )
    items += make_dir_pair(
        cat14, "mul_06", 3,
        "Appliance lessees face silent quarterly e-NACH debits with 2-hour notice, forfeit "
        "₹6,000 flat from their ₹12,000 security deposit at pickup, and waive Consumer "
        "Commissions in favour of the Lessor's in-house legal officer.",
        L(AR, FA, HD), "Three-way trap: 2-hour NACH (AR) + 50% flat deposit cut (HD) + officer arb (FA).",
        "Appliance lessees receive 24-hour pre-debit e-NACH alerts with 1-click cancel, "
        "get 100% of their ₹12,000 deposit refunded on intact pickup, and keep Consumer "
        "Commission remedies.",
        FAIR, "Fair appliance lease counterpart across all three dimensions.",
    )

    items += make_inv_group(
        cat14, "mul_g1", 3, L(AR, DS),
        "All three paraphrases combine silent trial-to-AutoPay billing with ad-broker selling.",
        [
            "Starting a 3-day ₹5 audio trial activates silent ₹1,999 annual UPI AutoPay "
            "billing without 24-hour notice and licenses your listening profile to ad brokers.",
            "Your listening profile is licensed to external ad brokers upon starting a 3-day "
            "₹5 audio trial, which rolls silently into ₹1,999 annual UPI AutoPay with no 24h alert.",
            "Absent 24-hour pre-debit alerts, our 3-day ₹5 audio trial auto-debits ₹1,999 "
            "yearly via UPI AutoPay while licensing your listening habits to external ad brokers.",
        ],
    )
    items += make_inv_group(
        cat14, "mul_g2", 3, L(FA, HD),
        "All three paraphrases combine flat lease deposit forfeiture with landlord-nominated arbitration.",
        [
            "The landlord automatically retains one month's rent from the security deposit "
            "for repainting, and all tenancy claims go solely before the landlord's nominated "
            "arbitrator, excluding Rent Courts.",
            "Tenancy claims are barred from Rent Courts and heard solely by the landlord's "
            "nominated arbitrator, while one month's rent is automatically withheld from the "
            "deposit for repainting.",
            "Excluding Rent Courts in favour of a sole arbitrator named by the landlord, "
            "this lease also deducts a mandatory one-month rent painting levy from the deposit.",
        ],
    )
    items += make_inv_group(
        cat14, "mul_g3", 3, L(AR, FA),
        "All three paraphrases combine asymmetric postal cancellation with company-selected arbitrator.",
        [
            "Online coaching subscriptions renew via standing card mandate unless cancelled "
            "by registered post 30 days ahead, and disputes are heard solely by an arbitrator "
            "chosen by the Institute's Board.",
            "Disputes go exclusively before a sole arbitrator selected by the Institute's "
            "Board, and online coaching subscriptions auto-renew unless cancelled via "
            "registered post 30 days prior.",
            "Unless a registered-post letter arrives 30 days ahead, online coaching plans "
            "auto-debit your card, with all disputes adjudicated solely by the Board's nominee.",
        ],
    )
    items += make_inv_group(
        cat14, "mul_g4", 3, L(DS, FA),
        "All three paraphrases combine bundled KYC lead brokering with unilateral NBFC arbitration.",
        [
            "Loan-comparison sign-up bundles irrevocable sale of your PAN and salary details "
            "to partner DSAs and refers every dispute to a sole arbitrator appointed by our CEO.",
            "Every dispute is referred to a sole arbitrator appointed by our CEO, and signing "
            "up for loan comparisons irrevocably authorises selling your PAN and salary data to DSAs.",
            "By using our loan comparison tool, your PAN and salary records are sold to "
            "external DSAs and any grievance is decided solely by our CEO's appointed arbitrator.",
        ],
    )
    items += make_inv_group(
        cat14, "mul_g5", 3, L(AR, HD),
        "All three paraphrases combine silent NACH rental escalation with non-refundable caution cut.",
        [
            "Furniture-rental NACH mandates auto-renew annually at +25% rates without pre-debit "
            "SMS, and 30% of your refundable security deposit is kept permanently for polishing.",
            "Thirty percent of your furniture security deposit is retained permanently for "
            "polishing, while annual NACH mandates renew silently at +25% tariff with no SMS.",
            "Without advance pre-debit SMS, furniture NACH mandates escalate 25% on automatic "
            "annual renewal, alongside a mandatory 30% polishing forfeiture from your deposit.",
        ],
    )
    items += make_inv_group(
        cat14, "mul_g6", 3, L(AR, DS, FA, HD),
        "All three paraphrases pack all four predatory traps into a single co-living agreement clause.",
        [
            "Resident rent auto-debits via UPI AutoPay with 1-hour notice and postal-only "
            "cancellation; ₹25,000 of the security deposit is non-refundable; resident KYC "
            "is sold to loan sponsors; and disputes go solely before Management's nominee.",
            "Management's nominee acts as exclusive sole arbitrator; resident KYC is sold to "
            "loan sponsors; ₹25,000 of the caution deposit is non-refundable; and rent renews "
            "via UPI AutoPay on 1-hour notice with postal-only exit.",
            "Under this co-living contract, ₹25,000 of your deposit is non-refundable, KYC "
            "is sold to external loan sponsors, UPI AutoPay renews with 1-hour notice and "
            "postal cancellation, and Management unilaterally appoints the sole arbitrator.",
        ],
    )

    items += [
        make_mft(
            cat14, 3,
            "Broadband subscribers face automatic 24-month NACH renewal without 24-hour SMS, "
            "and returning an intact router still forfeits 50% of the ₹4,000 router deposit.",
            L(AR, HD), "Silent NACH renewal (AR) + 50% intact router deposit forfeiture (HD).",
        ),
        make_mft(
            cat14, 3,
            "Uploading your resume authorises paid syndication to external insurance recruiters, "
            "and your ₹99 career-pro trial converts silently into ₹3,600 annual card billing.",
            L(AR, DS), "Paid external syndication of resume (DS) + silent ₹99-to-₹3,600 conversion (AR).",
        ),
        make_mft(
            cat14, 3,
            "Hostel admission forfeits 100% of the ₹40,000 caution deposit on early exit, and "
            "student contact lists are licensed to commercial credit-card and coaching sponsors.",
            L(DS, HD), "100% caution deposit forfeiture (HD) + commercial sponsor licensing (DS).",
        ),
        make_mft(
            cat14, 3,
            "Any wallet claim is decided solely by our Parent Bank's Legal VP barring Consumer "
            "Commissions, while transaction histories are sold to retail ad networks.",
            L(DS, FA), "Unilateral Legal VP arbitrator + waiver (FA) + transaction sale to ad networks (DS).",
        ),
        make_mft(
            cat14, 3,
            "Gym annual passes auto-renew 30 days early at revised rates unless cancelled in "
            "person at head office, and all disputes are arbitrated solely by the Founder's lawyer.",
            L(AR, FA), "Early revised auto-renew + in-person cancel (AR) + Founder's lawyer arbitrator (FA).",
        ),
        make_mft(
            cat14, 3,
            "Tenants pay a compulsory ₹30,000 painting forfeiture from their deposit, allow "
            "the broker portal to sell their PAN/salary leads to insurers, and waive Rent Courts "
            "in favour of the portal's legal officer.",
            L(DS, FA, HD), "Three-way tenancy portal trap: painting cut (HD) + lead sale (DS) "
            "+ officer arb (FA).",
        ),
        make_mft(
            cat14, 3,
            "Tablet-learning subscriptions renew silently via e-NACH without 24-hour SMS, "
            "forfeit ₹8,000 of the ₹12,000 device deposit on return, and sell parent phone "
            "lists to personal-loan call centres.",
            L(AR, DS, HD), "Three-way edtech trap: silent e-NACH (AR) + deposit cut (HD) + phone sale (DS).",
        ),
        make_mft(
            cat14, 3,
            "EV scooter leases auto-debit revised monthly tariffs with pre-debit SMS disabled, "
            "confiscate 100% of the ₹20,000 battery deposit on 9-month exit, and refer claims "
            "exclusively to an arbitrator named by the Lessor's Board.",
            L(AR, FA, HD), "Three-way EV lease trap: silent escalation (AR) + deposit "
            "confiscation (HD) + Board arb (FA).",
        ),
        make_mft(
            cat14, 3,
            "Matrimonial VIP packs re-bill ₹5,999 quarterly unless cancelled by notarised post "
            "45 days ahead, sell biodata and income proofs to wedding-loan brokers, and mandate "
            "sole arbitration by the Company Secretary.",
            L(AR, DS, FA), "Three-way matrimony trap: notarised 45d cancel (AR) + biodata "
            "sale (DS) + CS arb (FA).",
        ),
        make_mft(
            cat14, 3,
            "Coworking memberships silently roll over via saved card at +20% tariff, retain "
            "₹15,000 non-refundable desk deposit, license member directories to B2B cold-call "
            "brokers, and bar Consumer Commissions via Director-appointed arbitration.",
            L(AR, DS, FA, HD), "Four-label trap across coworking renewal, deposit, directory "
            "sale, and arbitration.",
        ),
        make_mft(
            cat14, 3,
            "Diagnostic health clubs auto-charge ₹2,999 annually without 24h alert, share "
            "cholesterol panels with pharma marketers as bundled consent, and force claims "
            "before the Lab Chain's Chief Counsel.",
            L(AR, DS, FA), "Silent annual charge (AR) + bundled pharma sharing (DS) + Chief "
            "Counsel arb (FA).",
        ),
        make_mft(
            cat14, 3,
            "PG student housing deducts a mandatory ₹12,000 whitewash fee from every caution "
            "deposit and routes monthly rent onto non-cancellable e-NACH mandates lacking "
            "24-hour pre-debit notices.",
            L(AR, HD), "Mandatory whitewash deduction (HD) + non-cancellable silent e-NACH (AR).",
        ),
        make_mft(
            cat14, 3,
            "Water-purifier subscriptions sell household TDS and address records to real-estate "
            "marketers and forfeit 100% of your ₹5,000 machine caution deposit if you relocate "
            "cities within 12 months.",
            L(DS, HD), "Selling household records (DS) + 100% deposit forfeiture on relocation (HD).",
        ),
        make_mft(
            cat14, 3,
            "Digital gold savings plans waive 24-hour UPI AutoPay pre-debit notifications, "
            "require branch visits to stop recurring debits, and submit disputes solely to "
            "an arbitrator handpicked by the Vault Operator.",
            L(AR, FA), "Waived 24h alert + branch-visit cancel (AR) + Vault Operator's handpicked arb (FA).",
        ),
        make_mft(
            cat14, 2,
            "Our co-living lease sends 24-hour UPI AutoPay reminders with instant app cancel, "
            "refunds 100% of your security deposit within 7 days minus actual utility bills, "
            "never sells KYC data, and preserves Rent Authority and Consumer Commission access.",
            FAIR, "Multi-clause fair benchmark explicitly clean across all four risk dimensions.",
        ),
        make_mft(
            cat14, 2,
            "Annual study-tablet plans let parents cancel recurring e-NACH in one click, "
            "return the full ₹10,000 tablet deposit upon intact return, keep student records "
            "off ad exchanges, and preserve District Consumer Commission filings.",
            FAIR, "Multi-clause fair edtech benchmark clean across all four risk dimensions.",
        ),
    ]

    return items
