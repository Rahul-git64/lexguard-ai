"""Batch 5: auto_renewal_subtle (46) and indian_register (48)."""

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
    # Category 9: auto_renewal_subtle — 46 items (14p, 3g, 9m)
    # =========================================================================
    cat9 = "auto_renewal_subtle"

    items += make_dir_pair(
        cat9, "ren_01", 3,
        "Introductory ₹49 monthly passes renew automatically into ₹3,999 annual commitments "
        "at our prevailing rate card without separate pre-debit intimation.",
        L(AR), "80x jump from ₹49 monthly intro to ₹3,999 annual commitment without notice.",
        "Introductory ₹49 monthly passes expire at Day 30 unless you actively confirm a renewal "
        "tier, preceded by a 24-hour pre-debit reminder for any recurring mandate.",
        FAIR, "Automatic expiry unless actively confirmed + 24h mandate reminder is fair.",
    )
    items += make_dir_pair(
        cat9, "ren_02", 2,
        "Although sign-up is completed in two taps inside the mobile app, disabling recurring "
        "billing requires emailing cancellations-desk@vendor-ops.example at least 30 days ahead.",
        L(AR), "In-app 2-tap sign-up paired with email-only cancellation 30 days in advance.",
        "Because sign-up is completed in two taps inside the mobile app, disabling recurring "
        "billing is available in two taps inside App Settings right up to renewal eve.",
        FAIR, "Symmetric two-tap in-app cancellation up to renewal eve is fair.",
    )
    items += make_dir_pair(
        cat9, "ren_03", 3,
        "Pausing your meal-kit box for a holiday week automatically resets and extends your "
        "paid auto-debiting annual lock-in for another twelve months without reminder.",
        L(AR), "Using a pause control covertly triggers a fresh 12-month auto-debiting lock-in.",
        "Pausing your meal-kit box skips deliveries and charges for the chosen week without "
        "extending your billing commitment or altering your anytime-cancel button.",
        FAIR, "Pause skips billing cleanly without extending commitment or blocking cancel.",
    )
    items += make_dir_pair(
        cat9, "ren_04", 3,
        "Uninstalling the app or deleting your profile leaves your NACH standing instruction "
        "active unless you separately submit a stamped cancellation form at our zonal branch.",
        L(AR), "Keeping NACH active after account deletion unless user visits zonal branch.",
        "Deleting your profile in-app automatically revokes our merchant subscription schedule "
        "and dispatches an instant mandate-cancellation confirmation email.",
        FAIR, "Account deletion automatically cancels merchant recurring billing.",
    )
    items += make_dir_pair(
        cat9, "ren_05", 3,
        "Annual domain-privacy add-ons are billed 21 days prior to expiry at whatever revised "
        "renewal tariff applies on that date, with pre-transaction emails suppressed.",
        L(AR), "Early 21-day debit + unannounced price hike + suppressed pre-debit emails.",
        "Annual domain-privacy add-ons send renewal notices 30 days and 24 hours before "
        "expiry stating the exact price and a one-click auto-renew toggle.",
        FAIR, "Clear 30-day and 24-hour price notices with 1-click auto-renew toggle.",
    )
    items += make_dir_pair(
        cat9, "ren_06", 2,
        "Free trial users who fail to complete a 6-step exit survey and live-agent retention "
        "chat before 5:00 PM on Day 6 are billed ₹2,499 via saved card.",
        L(AR), "Gating free-trial exit behind a live retention chat before Day 6 5 PM.",
        "Free trial users can click 'Cancel Trial' in one step without mandatory chat or "
        "surveys at any point before Day 7 midnight.",
        FAIR, "Frictionless one-step trial cancellation without mandatory retention chat.",
    )
    items += make_dir_pair(
        cat9, "ren_07", 3,
        "If a recurring debit fails for insufficient balance, our gateway silently splits the "
        "annual fee into weekly micro-debits without notice and locks the cancel button.",
        L(AR), "Silent micro-debit splitting + locking the cancel button traps the user.",
        "If a recurring debit fails for insufficient balance, we pause the plan after notifying "
        "you by email, charge zero penalty, and keep online cancellation enabled.",
        FAIR, "Clean pause on failed debit with zero penalty and open online cancellation.",
    )
    items += make_dir_pair(
        cat9, "ren_08", 3,
        "Promotional bundle subscribers automatically roll into three separate paid add-on "
        "mandates after 90 days unless each add-on is cancelled via separate helpline calls.",
        L(AR), "Splitting one promo bundle into three auto-paid mandates needing phone calls.",
        "Promotional bundle add-ons switch off automatically after 90 days unless you opt in "
        "to keep individual add-ons from your Subscriptions screen.",
        FAIR, "Automatic switch-off of promotional add-ons absent affirmative opt-in.",
    )
    items += make_dir_pair(
        cat9, "ren_09", 3,
        "Updating your expired debit card for a one-time book purchase automatically re-arms "
        "dormant recurring magazine subscriptions without prompt or pre-debit alert.",
        L(AR), "Silently re-arming dormant recurring subscriptions from a one-time checkout card.",
        "Payment cards entered for a one-time book purchase are never attached to dormant or "
        "recurring subscriptions without explicit mandate registration.",
        FAIR, "Strict isolation of one-time payment methods from recurring mandates.",
    )
    items += make_dir_pair(
        cat9, "ren_10", 2,
        "Annual antivirus licences auto-charge 35 days before your current year ends at a "
        "45% higher standard rate without advance reminder.",
        L(AR), "Charging 35 days early at a 45% markup with zero advance reminder.",
        "Annual antivirus licences charge on the renewal date only after a 30-day price email "
        "and a 24-hour pre-debit notification containing a cancel link.",
        FAIR, "On-date renewal preceded by 30-day and 24-hour notices + cancel link.",
    )
    items += make_dir_pair(
        cat9, "ren_11", 3,
        "Students enrolling in a 1-month crash course are silently placed on a recurring "
        "monthly mentorship debit that requires Principal counter-signature to terminate.",
        L(AR), "Bundling a 1-month course with recurring debits needing Principal sign-off.",
        "Students enrolling in a 1-month crash course pay a single one-time fee with zero "
        "recurring mentorship mandates attached.",
        FAIR, "Single fixed-term tuition payment with zero recurring mandates.",
    )
    items += make_dir_pair(
        cat9, "ren_12", 3,
        "When we launch a higher Pro+ tier, existing Pro subscribers are automatically "
        "migrated and billed the higher Pro+ recurring fee unless they mail an opt-out.",
        L(AR), "Negative-option tier upgrade increasing recurring charges unless opted out by post.",
        "When we launch a higher Pro+ tier, existing Pro subscribers stay on their current "
        "price unless they actively select Upgrade and confirm the revised mandate.",
        FAIR, "No automatic tier migration or price increase without affirmative upgrade.",
    )
    items += make_dir_pair(
        cat9, "ren_13", 2,
        "Online cancellation requests remain 'provisional' unless reconfirmed via a callback "
        "placed from an unknown landline number within 72 hours.",
        L(AR), "Invalidating online cancellations unless user catches an unscheduled landline call.",
        "Online cancellation requests take effect the instant you click Confirm on screen, "
        "with a downloadable cancellation receipt generated immediately.",
        FAIR, "Immediate final online cancellation with instant confirmation receipt.",
    )
    items += make_dir_pair(
        cat9, "ren_14", 3,
        "Complimentary airport-lounge trial memberships silently debit ₹6,500 annually from "
        "your linked credit card on Day 31 with pre-transaction SMS alerts turned off.",
        L(AR), "Silent ₹6,500 annual conversion after Day 30 with pre-debit SMS disabled.",
        "Complimentary airport-lounge trial memberships end automatically on Day 30 without "
        "storing or charging your credit card.",
        FAIR, "Cardless trial expiring automatically on Day 30 is fair.",
    )

    items += make_inv_group(
        cat9, "ren_g1", 3, L(AR),
        "All three variants combine silent renewal price escalation with email-30-day barriers.",
        [
            "Subscriptions renew automatically at our then-prevailing list price without "
            "prior alert unless you email billing-stop@service.example 30 days beforehand.",
            "Unless billing-stop@service.example receives your email at least 30 days ahead, "
            "your subscription auto-renews at the then-current list tariff with no pre-debit notice.",
            "Absent an email sent 30 days early to billing-stop@service.example, plans roll "
            "over automatically at updated list rates without advance debit notification.",
        ],
    )
    items += make_inv_group(
        cat9, "ren_g2", 3, L(AR),
        "All three variants enforce asymmetric offline cancellation for an online subscription.",
        [
            "Digital newspaper plans purchased on our website can be cancelled only by sending "
            "a speed-post letter to our circulation department.",
            "Although you subscribe to our digital newspaper online, recurring billing stops "
            "only upon receipt of a physical speed-post cancellation letter.",
            "To terminate an online digital newspaper subscription, subscribers must post a "
            "physical letter via speed post to our circulation desk.",
        ],
    )
    items += make_inv_group(
        cat9, "ren_g3", 2, FAIR,
        "All three variants provide symmetric online cancellation + >=24h pre-debit notice.",
        [
            "Every recurring plan includes a 24-hour pre-debit SMS with an opt-out link and "
            "one-click cancellation inside your web or app dashboard.",
            "You can cancel any recurring plan in one click from your app or web dashboard, "
            "and we send a 24-hour advance SMS reminder with an opt-out link before each debit.",
            "Before every recurring charge we dispatch a 24-hour SMS reminder carrying an "
            "opt-out link, alongside anytime one-click cancellation in your dashboard.",
        ],
    )

    items += [
        make_mft(
            cat9, 3,
            "Clicking 'Claim ₹1 Diwali Sticker Pack' activates a ₹499/month creator club "
            "auto-debiting via UPI AutoPay with pre-debit notifications suppressed.",
            L(AR), "Micro-price lure concealing a ₹499/month silent UPI AutoPay subscription.",
        ),
        make_mft(
            cat9, 3,
            "Corporate-email learners whose employer sponsorship lapses are silently billed "
            "₹1,800/month on their personal backup card without advance notice.",
            L(AR), "Silently shifting expired employer billing onto a personal card without notice.",
        ),
        make_mft(
            cat9, 3,
            "Downgrading or cancelling an annual cloud-storage plan is permitted only inside "
            "a 48-hour window occurring 60 days prior to the anniversary date.",
            L(AR), "Narrow 48-hour cancellation window hidden 60 days before renewal.",
        ),
        make_mft(
            cat9, 3,
            "Gift-card recipients who redeem a 3-month prepaid code must link e-NACH upfront "
            "and are billed ₹999/quarter silently once the gift code finishes.",
            L(AR), "Forcing e-NACH on prepaid gift redemption for silent post-gift billing.",
        ),
        make_mft(
            cat9, 3,
            "Cancelling auto-renewal forfeits access to already-paid remaining days of the "
            "current year unless you keep auto-debit active until the final day.",
            L(AR), "Punishing early auto-renew switch-off by revoking already-paid current-cycle days.",
        ),
        make_mft(
            cat9, 2,
            "Prepaid 90-day exam passes are strictly one-time purchases; we never store card "
            "tokens or create recurring mandates for prepaid passes.",
            FAIR, "Pure prepaid pass with zero stored card tokens or recurring billing.",
        ),
        make_mft(
            cat9, 2,
            "Turning off Auto-Renew right after subscribing keeps your paid annual benefits "
            "active for all 365 days while guaranteeing zero renewal debit next year.",
            FAIR, "Consumer-friendly immediate auto-renew toggle preserving full paid period.",
        ),
        make_mft(
            cat9, 2,
            "If we ever propose a subscription price increase, your recurring mandate will "
            "pause rather than charge the higher rate unless you approve the new price.",
            FAIR, "Pausing renewal unless the user affirmatively approves a price increase.",
        ),
        make_mft(
            cat9, 2,
            "UPI AutoPay mandates registered for your ₹149 monthly cloud plan can be paused "
            "or revoked anytime from either our app or your own UPI banking app.",
            FAIR, "Dual-surface self-serve revocation via merchant app and UPI app is fair.",
        ),
    ]

    # =========================================================================
    # Category 10: indian_register — 48 items (12p, 5g, 9m)
    # =========================================================================
    cat10 = "indian_register"

    items += make_dir_pair(
        cat10, "ind_01", 2,
        "Makaan handover ke time ₹1.50 lakh pagdi/security deposit mein se flat Rs. 35,000/- "
        "chuna-painting aur deep safai charge pakka katega, chahe deewar bilkul saaf ho.",
        L(HD), "Hinglish residential clause imposing mandatory flat Rs. 35,000 painting deduction.",
        "Makaan handover ke time ₹1.50 lakh refundable security deposit poora NEFT se 7 din "
        "mein wapas milega; normal wear-and-tear ya chuna-painting ka ek rupya nahi katega.",
        FAIR, "Hinglish residential clause guaranteeing full 7-day NEFT refund without painting cut.",
    )
    items += make_dir_pair(
        cat10, "ind_02", 2,
        "Agar 11-month lock-in khatam hone se pehle flat khali kiya, toh poora Rs. 2,00,000/- "
        "advance deposit zabt (forfeit) ho jayega, chahe naya kirayedar agle din aa jaye.",
        L(HD), "Hinglish lease clause forfeiting entire Rs. 2 lakh deposit despite replacement tenant.",
        "Agar 11-month period mein transfer ki wajah se flat khali karna pade, toh 1 mahine "
        "ka notice dene par poora Rs. 2,00,000/- advance deposit bina katouti lauta diya jayega.",
        FAIR, "Hinglish lease clause refunding full Rs. 2 lakh deposit on 1-month notice.",
    )
    items += make_dir_pair(
        cat10, "ind_03", 2,
        "Rs. 11/- ke 7-din trial ke baad aapke UPI AutoPay se bina kisi 24-ghante wale SMS "
        "alert ke seedha ₹2,999 salana kat jayega, aur band karne ke liye head office aana hoga.",
        L(AR), "Hinglish silent ₹11-to-₹2,999 UPI AutoPay debit + head-office visit cancellation.",
        "Rs. 11/- ke 7-din trial ke baad koi paisa tabhi katega jab aapko 24 ghante pehle SMS "
        "link milega, aur aap app se ek click mein kabhi bhi AutoPay band kar sakte hain.",
        FAIR, "Hinglish compliant 24-hour SMS link + one-click in-app AutoPay cancellation.",
    )
    items += make_dir_pair(
        cat10, "ind_04", 3,
        "Koi bhi lafda ya payment dispute hone par Company ke MD sahab khud apna sole "
        "arbitrator tay karenge, aur grahak Consumer Forum ya e-Daakhil mein case nahi daal sakta.",
        L(FA), "Hinglish unilateral arbitrator appointment by MD + e-Daakhil/Consumer Forum bar.",
        "Koi bhi payment dispute hone par grahak seedha District Consumer Commission, "
        "e-Daakhil portal, ya RBI Ombudsman mein apni shikayat darj kara sakta hai.",
        FAIR, "Hinglish clause explicitly preserving Consumer Commission, e-Daakhil, and Ombudsman.",
    )
    items += make_dir_pair(
        cat10, "ind_05", 2,
        "App par CIBIL check karte hi aap humein haq dete hain ki hum aapka Aadhaar-linked "
        "mobile number aur salary slip 50+ third-party DSA loan agents ko bech sakein.",
        L(DS), "Hinglish bundled consent selling Aadhaar-linked mobile and salary slips to DSAs.",
        "App par CIBIL check karne ke liye liya gaya mobile number aur PAN sirf bureau fetch "
        "ke kaam aata hai; kisi bhi DSA agent ya telemarketer ko kabhi nahi diya jata.",
        FAIR, "Hinglish strict purpose limitation barring DSA or telemarketer disclosure.",
    )
    items += make_dir_pair(
        cat10, "ind_06", 3,
        "Out of the Rs. 75,000/- token cum caution money paid via RTGS, Rs. 25,000/- shall be "
        "adjusted as non-refundable society entry and brokerage-cum-whitewash charges by Lessor.",
        L(HD), "Indian English lease clause turning Rs. 25,000 of caution money non-refundable.",
        "Society move-in charges, if levied by the RWA against official pucca receipt, are "
        "paid directly to the society, while 100% of the Rs. 75,000/- caution money stays refundable.",
        FAIR, "Direct RWA receipted payment keeping 100% of caution money refundable.",
    )
    items += make_dir_pair(
        cat10, "ind_07", 2,
        "Standing e-NACH ECS mandate of Rs. 4,500/- per quarter towards coaching test-series "
        "cannot be stopped online; parents must submit stamp-paper application 45 days prior.",
        L(AR), "Indian coaching NACH clause requiring physical stamp-paper notice 45 days ahead.",
        "Standing e-NACH mandate of Rs. 4,500/- per quarter sends an SMS 24 hours prior to "
        "debit and can be cancelled online from the parent portal without paperwork.",
        FAIR, "24-hour SMS alert and paperless parent-portal NACH cancellation.",
    )
    items += make_dir_pair(
        cat10, "ind_08", 3,
        "In the event of anychit/EMI dispute up to ₹5 lakh, sole arbitration shall vest in "
        "an advocate nominated by the NBFC's Zonal Recovery Head at Chennai, barring consumer courts.",
        L(FA), "Zonal Recovery Head nominating sole arbitrator + barring consumer courts.",
        "In the event of any EMI dispute up to ₹5 lakh, borrowers retain full statutory "
        "access to the RBI Integrated Ombudsman and Consumer Disputes Redressal Commissions.",
        FAIR, "Preserving RBI Integrated Ombudsman and Consumer Commission access.",
    )
    items += make_dir_pair(
        cat10, "ind_09", 3,
        "Kirana billing app ke free version mein dukandar aur grahakon ke khata-ledger mobile "
        "numbers FMCG aur NBFC partners ko commercial commission par share kiye jayenge.",
        L(DS), "Hinglish clause sharing customer khata-ledger phone numbers for NBFC commissions.",
        "Kirana billing app mein darj dukandar aur grahakon ke khata-ledger numbers encrypted "
        "rehte hain aur kisi FMCG ya NBFC company ko share ya sell nahi hote.",
        FAIR, "Hinglish encrypted khata-ledger guarantee with zero FMCG/NBFC sharing.",
    )
    items += make_dir_pair(
        cat10, "ind_10", 2,
        "Hostel mess caution deposit of INR 20,000/- shall stand 100% forfeited if ward leaves "
        "hostel mid-semester even on medical certificate.",
        L(HD), "100% forfeiture of INR 20,000 hostel caution deposit even on medical withdrawal.",
        "Hostel mess caution deposit of INR 20,000/- is refunded via IMPS within 10 working "
        "days upon mid-semester withdrawal after adjusting actual mess days availed.",
        FAIR, "IMPS refund within 10 working days minus actual mess days consumed.",
    )
    items += make_dir_pair(
        cat10, "ind_11", 3,
        "Matrimony Gold pack Rs. 3,600/- ti-mahi (quarterly) NACH se bina pre-debit message "
        "ke auto-renew hota rahega jab tak registered dak se 30 din pehle chिट्ठी na bheji jaye.",
        L(AR), "Hinglish silent quarterly NACH renewal + 30-day registered-post cancellation.",
        "Matrimony Gold pack Rs. 3,600/- ti-mahi renewal se 24 ghante pehle WhatsApp/SMS alert "
        "deta hai aur My Membership page se turant cancel ho jata hai.",
        FAIR, "Hinglish 24-hour alert + instant My Membership online cancellation.",
    )
    items += make_dir_pair(
        cat10, "ind_12", 3,
        "Leave-and-licence disputes in Pune/Bengaluru flats shall be settled solely by the "
        "Builder-Owner's legal retainer, waiving Rent Authority and Consumer Commission remedies.",
        L(FA), "Unilateral Builder-Owner retainer arbitration + Rent Authority/Consumer waiver.",
        "Leave-and-licence disputes shall be subject to competent local Rent Authorities and "
        "civil courts in accordance with applicable state tenancy legislation.",
        FAIR, "Statutory Rent Authority and local court competence is fair.",
    )

    items += make_inv_group(
        cat10, "ind_g1", 2, L(HD),
        "All three Indian-register variants impose a flat 1-month rent painting cut from pagdi/deposit.",
        [
            "Flat khali karte waqt ₹1,20,000 security deposit se ek mahine ka bhada (Rs. 24,000/-) "
            "painting charge ke naam par seedha kaat liya jayega.",
            "At the time of vacating possession, Lessor shall compulsorily deduct one month's "
            "rent of INR 24,000/- out of the ₹1.20 lakh interest-free deposit towards whitewashing.",
            "Chabi wapas karne par ₹1.20 lakh deposit mein se Rs. 24,000/- (1 month rent) "
            "compulsory distemper-painting deduction ke taur par katega hi katega.",
        ],
    )
    items += make_inv_group(
        cat10, "ind_g2", 2, L(AR),
        "All three Indian-register variants describe silent UPI AutoPay debit after a cheap trial.",
        [
            "Sirf ₹9 ke 3-din OTT trial ke khatam hote hi bina purv-suchna (prior SMS) ke "
            "₹1,499 salana UPI AutoPay se kat jayega.",
            "Immediately post your Rs. 9/- three-day OTT preview, INR 1,499/- per annum is "
            "debited via UPI AutoPay without any 24-hour pre-debit intimation.",
            "3-day Rs. 9/- trial samapt hote hi aapke linked UPI AutoPay mandate se ₹1,499 "
            "yearly plan bina advance alert ke charge kar liya jayega.",
        ],
    )
    items += make_inv_group(
        cat10, "ind_g3", 3, L(FA),
        "All three Indian-register variants vest sole arbitrator appointment in the Sahukar/NBFC.",
        [
            "Loan EMI vivad mein NBFC ke Legal GM dwara niyukt ekmatra arbitrator ka faisla "
            "antim hoga aur Consumer Court jana mana hai.",
            "For any EMI dispute, a sole arbitrator appointed unilaterally by the NBFC's "
            "General Manager (Legal) shall render a final decision, barring Consumer Courts.",
            "EMI se jude har vivad ka faisla sirf NBFC Legal GM ke chune hue sole arbitrator "
            "karenge; grahak Consumer Commission nahi ja sakta.",
        ],
    )
    items += make_inv_group(
        cat10, "ind_g4", 2, L(DS),
        "All three Indian-register variants sell user KYC/phone leads to third-party call centres.",
        [
            "Free kundli aur rashifal dekhne par aapka mobile number aur shehar partner "
            "insurance aur personal-loan call centres ko becha ja sakta hai.",
            "Using our complimentary kundli service authorises us to monetise your mobile "
            "number and city tier across third-party personal-loan and insurance call centres.",
            "Hamari muft rashifal seva use karne wale users ka phone number aur city data "
            "external loan wa insurance telemarketing agencies ko commercial basis par diya jata hai.",
        ],
    )
    items += make_inv_group(
        cat10, "ind_g5", 2, FAIR,
        "All three Indian-register variants state fair receipt-backed deposit refund with RWA clarity.",
        [
            "Bijli-paani ka aakhiri pucca bill clear hote hi poora ₹1 lakh security deposit "
            "10 din mein RTGS se wapas hoga; normal ghisaai (fair wear) ka paisa nahi katega.",
            "Within 10 days of clearing final BESCOM/BWSSB bills, the entire Rs. 1,00,000/- "
            "deposit shall be refunded via RTGS with zero cut for ordinary wear and tear.",
            "Final meter reading aur pucca utility bill chukane ke 10 din ke andar ₹1,00,000 "
            "deposit poora RTGS kar diya jayega; mamooli wear-and-tear par koi katouti nahi hogi.",
        ],
    )

    items += [
        make_mft(
            cat10, 2,
            "Token biana (earnest advance) of Rs. 51,000/- paid via UPI before melihat/inspection "
            "is 100% zabt even if landlord refuses to execute registered rent agreement.",
            L(HD), "Forfeiting Rs. 51,000 token biana when landlord himself refuses execution.",
        ),
        make_mft(
            cat10, 3,
            "DTH annual mega-pack of Rs. 4,200/- renews via standing SI/NACH at new MRP (+30%) "
            "without 24-hr SMS, and de-activation needs nodal office visit with set-top box.",
            L(AR), "Silent +30% NACH renewal without 24h SMS + physical office visit to cancel.",
        ),
        make_mft(
            cat10, 2,
            "Shaadi bio-data upload karte hi aap sehmat hain ki hum aapki income aur gotra/city "
            "profile jewellers, banquet brokers, aur honeymoon agents ko paid leads mein dein.",
            L(DS), "Bundling matrimonial bio-data upload with paid lead sales to wedding brokers.",
        ),
        make_mft(
            cat10, 3,
            "Chit-fund / gold-kitty disputes shall be heard solely by the Foreman's brother-in-"
            "law advocate as sole arbitrator, barring Consumer Commission and Registrar petitions.",
            L(FA), "Related-party unilateral arbitrator + statutory Registrar/Consumer bar.",
        ),
        make_mft(
            cat10, 3,
            "PG warden har resident ke ₹25,000 caution money mein se ₹7,500 'diwali bonus aur "
            "pankha servicing' ke naam par bina bill ke pakka kaat lega.",
            L(HD), "Arbitrary unbilled ₹7,500 deduction from PG caution money.",
        ),
        make_mft(
            cat10, 2,
            "Aapka ₹500 gas passbook security deposit connection surrender karne par 7 working "
            "days mein seedha Aadhaar-seeded bank khate mein NEFT ho jayega.",
            FAIR, "Hinglish fair 7-day NEFT refund of utility deposit upon surrender.",
        ),
        make_mft(
            cat10, 2,
            "Har mahine ₹199 UPI AutoPay katne se kam se kam 24 ghante pehle bank aur app dono "
            "SMS bhejte hain, aur aap BHIM/GPay/PhonePe ya hamare app se turant pause kar sakte hain.",
            FAIR, "Hinglish RBI-compliant 24-hour alert + multi-app instant pause.",
        ),
        make_mft(
            cat10, 2,
            "Aapka DigiLocker KYC data sirf RBI-regulated verification ke liye encrypted rehta "
            "hai; kisi bhi loan recovery ya marketing agency ko kabhi share nahi kiya jata.",
            FAIR, "Hinglish encrypted DigiLocker KYC privacy guarantee.",
        ),
        make_mft(
            cat10, 2,
            "Grahak kisi bhi samay National Consumer Helpline (1915) ya e-Daakhil par apni "
            "shikayat bina kisi arbitration rok-tok ke darj kara sakte hain.",
            FAIR, "Hinglish explicit preservation of NCH 1915 and e-Daakhil access.",
        ),
    ]

    return items
