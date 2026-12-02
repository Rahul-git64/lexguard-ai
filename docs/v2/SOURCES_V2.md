# LexGuard AI v2 — real-data source registry (to collect in CC-3)

Status: plan, written 2026-12-02 (CC-1). Nothing in this file has been downloaded yet.
URLs marked **(confirm)** are where we expect the material. The exact page URL is recorded at
collection time in each item's `source_url`. Facts about specific orders (amounts, dates) are
**leads from secondary reporting** and must be checked against the official copy before
anything is stored.

General rules for CC-3
- Prefer official government sources. Secondary sites (news, law blogs, private case
  databases) are used only to *find* an item; the stored file comes from the official host.
- Before downloading from any site, read its terms of use and `robots.txt`, and record both
  in the item's `licence_note`. Where terms forbid automated access, the **human downloads
  the file manually** (browser "Save as PDF" or official download button). No scraping.
- Record `source_url`, `retrieved_on`, `sha256` of the saved file, and `licence_note` for
  every item (AGENT_RULES_V2 §4.1). Keep the file exactly as downloaded.
- Polite automation only where allowed: one request at a time, under 1 request per second,
  identifiable but generic user agent, no login-gated content.
- Personal data: judgments may name individual consumers. Store as published, but show
  initials in the UI for individual complainants (meta `parties`).

## A. Real Indian consumer-online terms (target ≥ 15 services)

Purpose: the real-document test set for `consumer_online`, and examples for the demo.
Expected count: 15–20 documents (terms of use / conditions of use; plus a subscription or
refund policy where it is a separate page).

| # | Service (category) | Where (site → footer "Terms" / "Conditions of Use") | Obtain |
|---|---|---|---|
| 1 | Amazon.in (e-commerce) | amazon.in → Conditions of Use (confirm) | Human saves page as PDF |
| 2 | Flipkart (e-commerce) | flipkart.com → Terms of Use (confirm) | Human saves page as PDF |
| 3 | Myntra (e-commerce, fashion) | myntra.com → Terms of Use (confirm) | Human saves |
| 4 | Nykaa (e-commerce, beauty) | nykaa.com → Terms & Conditions (confirm) | Human saves |
| 5 | Swiggy (food delivery) | swiggy.com → Terms & Conditions (confirm) | Human saves |
| 6 | Zomato (food delivery) | zomato.com → Terms (confirm) | Human saves |
| 7 | Zepto or Blinkit (quick commerce) | zeptonow.com / blinkit.com → Terms (confirm) | Human saves |
| 8 | Netflix India (subscription video) | help.netflix.com → Terms of Use, India version (confirm) | Human saves |
| 9 | JioHotstar (subscription video) | Service site → Terms of Use (confirm current brand and URL) | Human saves |
| 10 | Spotify India (subscription music) | spotify.com/in → Legal → Terms of Use (confirm) | Human saves |
| 11 | BookMyShow (ticketing) | in.bookmyshow.com → Terms & Conditions (confirm) | Human saves |
| 12 | MakeMyTrip (travel) | makemytrip.com → User Agreement (confirm) | Human saves |
| 13 | Uber India or Ola (ride-hailing) | uber.com/legal (India terms) / olacabs.com → Terms (confirm) | Human saves |
| 14 | Paytm or PhonePe (payments, subscriptions) | Site → Terms & Conditions (confirm) | Human saves |
| 15 | An edtech service (e.g. PhysicsWallah, BYJU'S) | Site → Terms of Use / Refund policy (confirm) | Human saves |
| 16 | A gaming platform (e.g. Roblox — already have a PDF; plus one Indian gaming app) | Site → Terms of Use (confirm) | Already held for Roblox (re-record provenance); human saves the other |
| 17 | A BNPL / lending app (terms + key fact statement) | Lender site (confirm) | Human saves |

Licence note: these are copyrighted company documents, kept for non-commercial research and
evaluation. Do not redistribute in the public repo if the site's terms forbid it. Instead,
store `sha256` + `source_url` and keep the file in git-ignored `data/raw/terms/`. **Open item
for the human:** decide whether excerpts may be shown in the deployed demo (lead to check:
fair dealing for research / criticism under Copyright Act, 1957 s.52 — not verified).

## B. Real cases and orders (target ≥ 40)

| # | Source | What it contains | Licence / terms notes | How to obtain | Expected count |
|---|---|---|---|---|---|
| B1 | **Central Consumer Protection Authority (CCPA)** orders — Department of Consumer Affairs site, doca.gov.in → CCPA section (confirm exact page) | Suo-motu orders on dark patterns, misleading ads, unfair trade practices. Leads from news: orders against PhysicsWallah and McAfee on dark patterns (reported as 2026); a reported Zepto order (single source) — all to verify on the official copy | Government publication; read the site's copyright / terms page and record it | Direct PDF download if linked publicly; else the human downloads | 8–15 |
| B2 | **Competition Commission of India (CCI)** — cci.gov.in → orders (confirm) | Abuse-of-dominance orders touching consumer terms on digital platforms. Lead: Google Play billing order (Oct 2022) and later orders on the user-choice billing system (2024) — verify | Government site; record terms | Direct PDF download | 3–6 |
| B3 | **NCLAT** — nclat.nic.in (confirm) | Appeals from CCI orders. Lead: the appeal on the Google Play billing order (penalty figure differs across reports — read the order) | Government site | Direct PDF download | 1–3 |
| B4 | **Consumer Commissions via e-Jagriti** — e-jagriti.gov.in (confirm); legacy **CONFONET** judgment search — confonet.nic.in (Judgement Search) | NCDRC, State and District Commission judgments: subscriptions, refunds, e-commerce, online services, arbitration clauses in consumer contracts | Government portal; check terms and robots; judgment search is interactive | **Human searches and downloads** (no automated scraping of the search UI) | 15–25 |
| B5 | **Supreme Court of India** — sci.gov.in judgments (confirm) | Leading judgments on consumer disputes vs arbitration and on unilateral arbitrator appointment (leads only: Emaar MGF v. Aftab Singh; Perkins Eastman v. HSCC; TRF v. Energo; CORE v. ECI-SPIC-SMO-MCML) | Government publication | Direct PDF download of the official copy | 3–6 |
| B6 | **High Courts** — judgments.ecourts.gov.in / individual High Court sites (confirm) | Unfair standard-form terms, arbitration clauses in consumer-facing contracts, digital platform terms | Government portals | Human search and download | 2–5 |
| B7 | **Grahak-Nyay datasets** (JUSTNLP 2025; code and data at github.com/ShreyGanatra/GrahakNyay per the ACL Anthology page) | Consumer-law Q&A sets (GeneralQA, SectoralQA, SyntheticQA) and NyayChat conversations — **not** court judgments. Use only for chat evaluation, if the licence allows | **Checked 2026-12-02 through the GitHub API: no licence.** The repo's `license` field is empty and `/license` returns 404; the repo has no LICENSE file. Without a licence we have no right to reuse it, so **do not use**. Contents seen: `data/GeneralQA`, `data/NyayChat`, `data/SectoralQA` plus `code/`. No folder of court judgments is present, so the "570 judgments" mentioned in the task prompt was not found in the public repo. Ask the authors, or use only if they add a licence. Synthetic items must never be shown as real cases | none | Not used |

Finding aids (lead discovery only, never the stored copy): LiveLaw and Bar & Bench consumer
digests, SpicyIP, law-firm notes, and Indian Kanoon (a private aggregator — check its terms;
download the official copy instead).

Target mix for ≥ 40 verified cases: about 10 regulator orders (CCPA / CCI) + 20–25 consumer
commission judgments + 5–8 court judgments, spread across the clause types in DESIGN §1a.
Each needs ≥ 1 `clause_types` entry.

## C. Statute and instrument texts (official sources)

| # | Instrument | Official source (confirm exact URL at collection) | Notes |
|---|---|---|---|
| C1 | Consumer Protection Act, 2019 | indiacode.nic.in; egazette.gov.in | Core: definitions, Commissions, CCPA, limitation |
| C2 | Consumer Protection (E-Commerce) Rules, 2020 | consumeraffairs.nic.in / doca.gov.in; egazette.gov.in | Check amendments |
| C3 | CCPA Guidelines for Prevention and Regulation of Dark Patterns, 2023 | doca.gov.in / egazette.gov.in | Annexure list of dark patterns |
| C4 | Consumer Protection (Jurisdiction of the District Commission, the State Commission and the National Commission) Rules (lead: 2021) | egazette.gov.in | Pecuniary limits — confirm current version |
| C5 | Digital Personal Data Protection Act, 2023 and DPDP Rules | meity.gov.in; egazette.gov.in | Confirm the Rules' notification and commencement dates |
| C6 | Information Technology Act, 2000 (s.43A) and SPDI Rules, 2011 | indiacode.nic.in; meity.gov.in | Confirm status after DPDP commencement |
| C7 | Arbitration and Conciliation Act, 1996 (incl. Seventh Schedule) | indiacode.nic.in | |
| C8 | Indian Contract Act, 1872 | indiacode.nic.in | Sections to read: 23, 28, 74 (leads) |
| C9 | RBI Digital Payments – E-mandate Framework, 2026 (`RBI-EMANDATE-2026`, RBI/CO.DPSS.POLC.No.S56/02.14.003/2026-27, 21 April 2026 per AGENTS.md) | rbi.org.in notifications | Already referenced in v1; re-record provenance |
| C10 | RBI Integrated Ombudsman Scheme (current version) | rbi.org.in | Confirm scope for e-mandate / payment disputes |
| C11 | Competition Act, 2002 (s.4) | indiacode.nic.in | Context for CCI orders only |
| C12 | Copyright Act, 1957 | indiacode.nic.in | Only if `content_licence_grab` guidance is kept |
| C13 | National Consumer Helpline / e-Daakhil / e-Jagriti filing guidance | consumerhelpline.gov.in; e-jagriti.gov.in | Forum `how_to_file` and `link` fields |

Licence notes: Indian statutes, rules and court judgments are generally not subject to
copyright for reproduction (lead: Copyright Act s.52(1)(q) — **verify**). Record each site's
own terms of use anyway. Store the PDFs in `legal/sources/` with sha256. Store large Gazette
PDFs git-ignored with hash only.

## Collection status after CC-3 (2026-12-02/03)

Counts come from `reports/v2_data_inventory.json` (run `python -m scripts.v2.data_inventory`).

- **Automated, allowed hosts.** Only two official hosts answered politely: `consumeraffairs.gov.in`
  (Acts and Rules page) and `ccpa.doca.gov.in` (CCPA orders list). Their robots.txt files impose
  no restriction, and requests ran at 1 per second. Terms-of-use pages of both sites were not
  read by a human yet, so `licence_note` says "not yet confirmed".
- **Blocked or manual only.** `indiacode.nic.in` and `www.meity.gov.in` returned HTTP 403 and
  `www.rbi.org.in` returned 418 to an automated request; `egazette.gov.in`, `e-jagriti.gov.in`,
  `confonet.nic.in`, `ncdrc.nic.in` and the court sites are search portals. All of these are in
  `MANUAL_ONLY` in `scripts/v2/fetch_official.py` and are covered by `HUMAN_DOWNLOADS.md`.
- **CCPA orders.** The portal lists 238 orders (`data/catalogs/ccpa_orders_catalog.json`). We
  requested 26 chosen for relevance to consumer-online terms and dark patterns. One (Flinto
  Learning Solutions, 2025-03-13) is a 0-byte file on the official site and was not stored.
  Of the 25 originals stored, 2 have `meta.json` (status `collected`); the other 23 are drafts that a
  human reviewer must classify (see `meta.draft.json`, which lists candidate sentences).
- **Instruments.** 11 official PDFs from the Acts and Rules page are stored (Consumer Protection
  Act 2019 and its notifications, E-Commerce Rules 2020 with corrigendum and the 2021 and 2026
  amendments, Dark Patterns Guidelines 2023, Jurisdiction Rules 2021, Consumer Commission Rules and
  Procedure Regulations 2020). Whether each is the *current consolidated* text is `unknown`.
- **Not collected, by design.** CCI, NCLAT, Supreme Court and High Court material, e-Jagriti and
  CONFONET judgments, DPDP, Arbitration Act, Contract Act, RBI instruments, and company terms
  of service: manual only (`HUMAN_DOWNLOADS.md`). The press-reported leads (CCPA v. PhysicsWallah,
  McAfee, Zepto; PharmEasy) were all found on the official list; PhysicsWallah (2026-06-01) and
  McAfee (2026-05-20) match the dates in the press reports we had. The Zepto order is dated
  2025-12-04 on the official list.

## Expected totals after CC-3
- Terms documents: 15–20 (git-ignored originals; hashes tracked).
- Cases / orders: ≥ 40 `verified` (meta tracked; originals tracked if ≤ 5 MB and the terms allow).
- Statute texts: 10–13 instruments, each with provisions quoted into the KG.
