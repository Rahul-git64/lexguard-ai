# Human download checklist (about 2 hours)

Why you: these sites block automated downloads or need a person to search, so a program must
not fetch them. You save files by hand; one script then files them with proof of where they came
from. Do the parts in order of value. Parts 1 and 2 matter most.

## 0. Setup (5 min, once)

1. Make sure the folder `data\inbox\` exists in the project (it may already).
2. Open `data\inbox\manifest.csv` in Excel or Notepad. It already has rows from the automatic
   downloads. **Keep the first line** (`filename,source_url,retrieved_on,kind,notes`) and add one
   new line per file you save.
3. For every file you save, write down in the manifest:
   - `filename`: exactly the name you saved it under, in `data\inbox\`
   - `source_url`: the address of the page you saved it from (copy from the browser address bar)
   - `retrieved_on`: today's date as `YYYY-MM-DD`
   - `kind`: `terms`, `case` or `statute`
   - `notes`: see each part below. Pieces are separated by `|` with no spaces around it.
4. Saving a web page as PDF: press **Ctrl+P**, choose destination **Save as PDF**, **Save**,
   pick `data\inbox\`. For a PDF the site offers as a download, just save it into `data\inbox\`.

When you are done with any part, tell Claude "inbox ready" and run the check in section 4.

## 1. Court and tribunal judgments (about 70 min) — most important

Goal: 20–25 final judgments about online services, subscriptions, e-commerce or app terms.

**Where to search (use whichever works; names of menus may differ from this list)**
1. https://e-jagriti.gov.in : look for the judgments or case search for Consumer Commissions.
2. https://confonet.nic.in : its FAQ says there is a "Judgement Search" (older cases).
3. High Courts and the Supreme Court: use the court's own "Judgments" page.

**Which results to pick**
- A **final judgment or final order**, not an interim order, adjournment or notice.
- The complaint is about an **app, website, online platform, subscription or e-commerce seller**.
- English text. Newest first. Prefer National Commission (NCDRC) and State Commissions; then
  District Commissions; then High Court or Supreme Court if it is about consumer contracts.
- Skip anything you cannot open or that is a scanned photo of poor quality.

**Search phrases by topic (try 2–3, take the best 2–3 judgments for each topic)**

| Topic | Try these phrases |
|---|---|
| Auto-renewal | "auto renewal subscription deducted without consent"; "e-mandate recurring debit subscription cancel refund"; "free trial converted to paid subscription" |
| Price rise on renewal | "subscription renewal price increased unfair trade practice"; "renewal charged higher than agreed" |
| Data sharing | "personal data shared with third party without consent consumer complaint"; "privacy policy data sold deficiency in service" |
| Forced arbitration | "arbitration clause consumer complaint maintainable"; "terms and conditions arbitration consumer commission jurisdiction" |
| Company picks the arbitrator | "sole arbitrator appointed by the company consumer"; "unilateral appointment of arbitrator consumer contract" |
| Group complaints | "class action waiver consumer"; "consumers same interest complaint online platform" |
| No refunds | "no refund policy unfair trade practice online"; "non-refundable subscription fee consumer commission" |
| Company changes terms | "unilateral change of terms and conditions unfair contract"; "terms changed without notice consumer" |

**Save each judgment**
- File name: `<forum>-<year>-<party-one>-v-<party-two>.pdf`, all lowercase, dashes only. Example:
  `ncdrc-2024-subscriber-v-streaming-co.pdf`.
- Manifest row: `kind` = `case`, `notes` =
  `case_id=<same as the file name without .pdf>|title=<title as printed>|forum=<court or commission name>|forum_type=<one of: consumer_commission, high_court, supreme_court, tribunal>|date=YYYY-MM-DD|case_number=<as printed, optional>`
- Example row:
  `ncdrc-2024-a-v-b.pdf,https://example.gov.in/the-page-you-used,2026-12-03,case,case_id=ncdrc-2024-a-v-b|title=A v B|forum=National Consumer Disputes Redressal Commission|forum_type=consumer_commission|date=2024-05-17`
- If the date, forum or title is unclear, leave that piece out. Do not guess.

## 2. Statutes the computer was not allowed to fetch (about 25 min)

The Consumer Protection Act, E-Commerce Rules, Dark Patterns Guidelines and related rules are
**already downloaded** automatically. Please save these by hand from the official site:

| # | Instrument | Where (official site) | Save as |
|---|---|---|---|
| 1 | Digital Personal Data Protection Act, 2023 | meity.gov.in or egazette.gov.in (search the title) | `dpdp_act_2023.pdf` |
| 2 | DPDP Rules (the latest version notified) | meity.gov.in or egazette.gov.in | `dpdp_rules.pdf` |
| 3 | Arbitration and Conciliation Act, 1996 (with the Schedules) | indiacode.nic.in (search the title, download the PDF) | `arbitration_conciliation_act_1996.pdf` |
| 4 | Indian Contract Act, 1872 | indiacode.nic.in | `indian_contract_act_1872.pdf` |
| 5 | RBI framework on e-mandates / recurring payments, 2026 (the one our notes call `RBI-EMANDATE-2026`) | rbi.org.in → Notifications; search "e-mandate" | `rbi_emandate_framework_2026.pdf` |
| 6 | RBI Integrated Ombudsman Scheme (current version) | rbi.org.in | `rbi_integrated_ombudsman_scheme.pdf` |
| 7 | How to file a complaint: e-Daakhil / e-Jagriti user guide, and National Consumer Helpline page | e-jagriti.gov.in and consumerhelpline.gov.in (Save page as PDF) | `how_to_file_e_jagriti.pdf`, `national_consumer_helpline.pdf` |

Manifest row: `kind` = `statute`, `notes` = `instrument=<full title>|current_version=<yes, no or unknown>`.
Write `yes` only if the site says it is the latest consolidated version. Otherwise write `unknown`.

## 3. Company terms of service (about 35 min, optional but useful)

These are kept **only on your computer** for testing. They are not published and not committed.
Save each service's terms page as PDF into `data\inbox\` as `terms-<service>.pdf`.

Open the site in a browser, scroll to the very bottom of the home page, and click the link in
the footer called "Terms", "Terms of Use", "Terms and Conditions" or "Conditions of Use"
(wording differs by site). Then Ctrl+P → Save as PDF.

| # | Service | File name |
|---|---|---|
| 1 | Amazon India (amazon.in) | `terms-amazon.pdf` |
| 2 | Flipkart | `terms-flipkart.pdf` |
| 3 | Myntra | `terms-myntra.pdf` |
| 4 | Nykaa | `terms-nykaa.pdf` |
| 5 | Swiggy | `terms-swiggy.pdf` |
| 6 | Zomato | `terms-zomato.pdf` |
| 7 | Zepto or Blinkit | `terms-zepto.pdf` |
| 8 | Netflix India (help.netflix.com, India terms) | `terms-netflix.pdf` |
| 9 | JioHotstar | `terms-jiohotstar.pdf` |
| 10 | Spotify India | `terms-spotify.pdf` |
| 11 | BookMyShow | `terms-bookmyshow.pdf` |
| 12 | MakeMyTrip | `terms-makemytrip.pdf` |
| 13 | Uber India or Ola | `terms-uber.pdf` |
| 14 | Paytm or PhonePe | `terms-paytm.pdf` |
| 15 | An edtech service (for example PhysicsWallah or BYJU'S) | `terms-edtech.pdf` |
| 16 | A gaming service (we already have Roblox) | `terms-gaming.pdf` |
| 17 | A pay-later / lending app | `terms-lending.pdf` |

Manifest row: `kind` = `terms`, `notes` = `service=<name>`.

## 4. Check and file everything (5 min)

Open a terminal in the project folder and run, one line at a time:

```powershell
.venv\Scripts\python.exe -m scripts.v2.ingest_manual --dry-run
```
It prints `OK` for each good row or `SKIP` with the reason (missing file, bad date, and so on).
Fix any `SKIP` lines in the manifest, then:

```powershell
.venv\Scripts\python.exe -m scripts.v2.ingest_manual
.venv\Scripts\python.exe -m scripts.v2.build_case_meta
.venv\Scripts\python.exe -m scripts.v2.data_inventory
```
The last command prints the counts. Send them to Claude.

**Do not** download from any website that asks you to log in, solve a CAPTCHA, or accept special
terms for automated use. If a site seems to forbid copying, skip it and tell Claude.
