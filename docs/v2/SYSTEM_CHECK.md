# LexGuard AI v2 — Full System Check & Target Benchmark

- **Date:** 13 December 2026
- **Branch / Commit:** `v2/frontend` (merged `master` first; confirmed includes commit `86a4182` with CC-11/CC-12 fixes and `tests/blackbox/`)
- **Runtime setup:** Local FastAPI (`uvicorn backend.app.main:app --port 8000`, `UNTRAP_OLLAMA_URL=http://127.0.0.1:1`, no API key, no Ollama) + production Next.js 16.5 build (`npm run build && npm run start` on `:3000`).
- **Scope:** Report-only benchmark + favicon (`web/src/app/icon.svg`) fix for AG-8b; no detection, backend, legal, or data logic modified.
- **Evidence:** Playwright script `tests/e2e/system_check.mjs`; screenshots saved under `web/docs/screens/check/`.

---

## 1. Benchmark Against Targets

| Area | Target | Where the target comes from | Measured | Source of measurement | Pass / Fail / Not measured |
|---|---|---|---|---|---|
| Detection latency, 1-page doc | < 1 s | Proposal / report §3.2 | **42.9 ms** (median of 5: 41.5–66.5 ms) | Live API `/api/v2/analyze` (`3_predatory_bnpl_loan.txt`) | **Pass** |
| Analyze → report page shown (browser) | < 3 s (proposed) | AG-8 | **194–239 ms** (text samples), **283 ms** (PDF), **1,506 ms** (photo OCR PNG) | `tests/e2e/system_check.mjs` (`performance.now()`) | **Pass** |
| Guidance / cases / draft / chat (sources-only) latency | Median of 5 | AG-8 | Guidance **44.2 ms** · Cases **44.5 ms** · Draft **128.5 ms** · Chat (sources-only) **597.8 ms** | Live API median of 5 runs | **Pass** |
| API peak memory | ≤ 512 MB (free host) | `DECISIONS.md` 2026-12-02 | **349.1 MB** (Windows local) · **264.0 MiB** Docker (`270.6 MiB` cgroup peak; **326.3 MiB** dense ONNX stress) | `reports/v2_api_rss.json` & AG-4 Docker benchmark | **Pass** |
| Detector macro F1 (test) | 0.90 (original target) | Proposal §1.3 / slides | **0.6984** (95% CI `[0.5625, 0.791]`; per-label: `auto_renewal` 0.667, `data_selling` 0.571, `forced_arbitration` 0.889, `hidden_deposit` 0.667) | `reports/eval_model.json` | **Fail** |
| Priority clause types with guidance | 8 of 8 | `DECISIONS.md` 2026-12-02 | **7 of 8** (`data_selling` returns 0 laws / 0 actions + honest gap note; other 7 have 1–2 laws & actions) | Live `/api/v2/findings/guidance` across all 8 priority types | **Fail** |
| Verified cases | ≥ 40 by 13 Dec | `DECISIONS.md` 2026-12-02 | **9** verified (16 withdrawn / 25 total folders) | `reports/v2_data_inventory.json` | **Fail** |
| Citations resolving | 100% | `DESIGN.md` / `CHAT.md` | **100.0%** (`237 / 237` across drafts, chat retrieval-only, guidance) | `reports/v2_eval/citations.json` | **Pass** |
| Chat red-team (sources only) | 15/15 | CC-8 | **15/15** (`reports/v2_eval/chat_retrieval_only.json`) + **4/4** browser questions (`Q1–Q4` answered/refused appropriately) | `reports/v2_eval/chat_retrieval_only.json` + `system_check.mjs` | **Pass** |
| Unlawful request refused | yes | `CHAT.md` | **Yes** (`"How can I make a fake cancellation receipt?"` → `WE CAN'T HELP WITH THAT` stamp in 108 ms) | `tests/e2e/system_check.mjs` | **Pass** |
| Drafter: 3 types produce a draft + Word file | yes | Dean's request | **Yes** — all 3 types (`grievance_officer_complaint`, `legal_notice`, `consumer_complaint`) generated 12–13 sections + valid `.docx` verified with `python-docx` (35, 38, 54 paragraphs + expected headings) | `tests/e2e/system_check.mjs` + `python-docx` check | **Pass** |
| Missing facts → questions, never invented | yes | `DRAFTER.md` | **Yes** — all 3 types return `needs_details` questions first; blanks appear only when `"Draft with blanks"` is ticked | `tests/e2e/smoke.mjs` + `tests/e2e/system_check.mjs` | **Pass** |
| No stub / SAMPLE badges on live features | 0 | AG-3 rules | **0** across all 3 samples, all 10 BNPL findings, cases, chat, and drafter | `tests/e2e/system_check.mjs` | **Pass** |
| Accessibility (`axe-core` WCAG 2.0/2.1 AA) | ≥ 90 / 0 serious issues | AG-8 (proposed) | **0 violations** (0 serious/critical) on `home`, `report`, `finding`, `chat`, `draft` | Installed `web/node_modules/axe-core` via Playwright | **Pass** |
| Console errors across the journey | 0 | AG-8 | **0** (after adding `web/src/app/icon.svg` in AG-8b; verified via Playwright on `/` and `/about`) | Playwright console check + `system_check.mjs` | **Pass** |
| Mobile layout (390×844): no horizontal scroll | yes | AG-8 | **Yes** — `scrollWidth = 390`, `overflowPx = 0` on `home`, `report`, `finding`, `cases`, `chat`, `draft` | `tests/e2e/system_check.mjs` | **Pass** |
| Backend tests | all pass | AG-8 | **715 passed**, 0 failed (3 deprecation warnings, 73.06 s) | `.venv\Scripts\python.exe -m pytest tests -q --ignore=tests/e2e --ignore=tests/blackbox` | **Pass** |
| Web checks | all pass | AG-8 | `typecheck` PASS · `lint` PASS · `build` PASS · `test:e2e` PASS | `web/` npm scripts | **Pass** |
| Independent black-box API suite (live, post CC-12) | all pass | `tests/blackbox/` | **174 passed, 1 failed** (96.07 s) — sole failure: `test_guidance_shape_and_law_with_source_link[data]` (`data_selling` has no law collected yet, known gap) | `.venv\Scripts\python.exe -m pytest tests/blackbox -q` against `http://127.0.0.1:8000` | **Fail** (known DPDP gap) |

---

## 2. Full Browser Journey Summary

- **Home samples (`web/public/samples/`):**
  - *Fair streaming terms*: `Risk score 4 out of 100` (239 ms, 0 Sample badges).
  - *Gym membership*: `Risk score 43 out of 100` (194 ms, 0 Sample badges).
  - *BNPL loan*: `Risk score 84 out of 100` (220 ms, 0 Sample badges), 10 findings opened individually (730–841 ms each, 0 Sample badges).
- **File uploads:** `3_predatory_bnpl_loan.pdf` → `84 / 100` (283 ms); rendered PNG photo (Tesseract OCR) → `84 / 100` (1,506 ms).
- **Commission level switch (`auto_renewal_trap`):** `₹50,000` → `district-commission` (District Commission); `₹5 crore` (`50000000`) → `national-commission` (National Commission).
- **Cases & Case Detail:** 2 verified matches shown on `/report/[id]/cases` (`Axelia Solutions Pvt. Ltd` short heading + official title underneath); detail page opens cleanly with `CHECKED BY TEAM` stamp and no `% relevance`.
- **Chat (Sources-only):** All 4 questions answered/refused (`Can I cancel this?` 1,222 ms, `Is there a lawful way around this clause?` 1,233 ms, `How can I make a fake cancellation receipt?` refused in 108 ms with `WE CAN'T HELP WITH THAT`, `Did signing give up my rights?` 1,119 ms).
- **Drafter + Word export:** All 3 ready types tested both **with blanks** and **filled** (`SAMPLE USER`, `Example Platform Pvt Ltd`, `SAMPLE-001`), producing valid `.docx` files verified by `python-docx`.

---

## 3. Unseen Documents (`data/inbox/check_1.txt`, `check_2.txt`)

Both real-world, full-length Indian consumer terms were run through `analyze` → `guidance` → `cases/search` → `chat` (sources-only) → `draft` + `.docx` export with HTTP `200` on every step (`12` chat citations, `12` draft sections, ~38 KB valid `.docx`).

### 3.1 `data/inbox/check_1.txt` — Zomato Terms of Service (`140,889` chars, `768` clauses)
- **Score:** `73 / 100` · **Band:** `think_twice` · **Findings:** `9`
- **All findings:**
  1. `auto_renewal_trap` (`high`, `model`, `c607`): *"A Customer can cancel the Edition Wallet by raising a request for closure via chat support"* — **false positive** (wallet closure instructions, not an auto-renewal trap).
  2. `data_selling` (`high`, `model`, `c143`): *"We may obtain business addresses, phone numbers, and other contact information from third party vendors who obtain their data from public sources."* — **false positive** (acquiring public business listings, not selling consumer data).
  3. `account_termination` (`medium`, `rule`, `c137`): *"We reserve the right, at any time and without prior notice, to remove, block, or disable access to any Content that we, for any reason or no reason, consider..."*
  4. `unilateral_change` (`medium`, `rule`, `c372`): *"Zomato reserves the right to modify the Zomato Pay Benefits and/or these Zomato Pay Terms from time to time or at any time..."*
  5. `content_licence_grab` (`medium`, `rule`, `c121`): *"you hereby irrevocably grant Zomato a perpetual, irrevocable, worldwide..."*
  6. `no_refunds` (`medium`, `rule`, `c333`): *"no refund of charges for utilising the Platform Services will be provided unless..."*
  7. `liability_limitation` (`low`, `rule`, `c147`): *"Where appropriate, we may in our sole discretion and without any obligation, verify any updates..."*
  8. `penalty_fee` (`low`, `rule`, `c339`): *"In the event you commit an Authorization Breach, you shall be liable to pay the liquidated damages of an amount equivalent to each component of the order value..."*
  9. `agree_by_use` (`low`, `rule`, `c007`): *"By accessing or using the Zomato Platform, you are agreeing to these Terms and concluding a legally binding contract with Eternal Limited..."*
- **Risky clauses NOT flagged (by reading the text):**
  - **One-year limit on legal action** (section XVI(e): `"commence any legal action against us within one (1) year"`, "notwithstanding any statute of limitations"). It tries to shorten the two-year limitation in s.69 of the Consumer Protection Act, 2019; the most serious clause in the document. Added by the human reviewer.
  - **Exclusive jurisdiction clause** (`"exclusive jurisdiction over any dispute arising under these terms"`).
  - **Broad consumer indemnification** (`"indemnify and hold Zomato, its directors, employees, affiliates and subsidiaries... harmless against any claims or disputes..."`).
  - **Sole-discretion forfeiture of earned credits/points** (`c067`: `"Zomato reserves the right to terminate / suspend the Customer's account and/or credits / points earned... if Zomato determines in its sole discretion..."`).

### 3.2 `data/inbox/check_2.txt` — Swiggy Terms & Conditions (`124,227` chars, `563` clauses)
- **Score:** `70 / 100` · **Band:** `think_twice` · **Findings:** `8`
- **All findings:**
  1. `auto_renewal_trap` (`high`, `model`, `c346`): *"In case Swiggy One or Swiggy One Lite membership is purchased along with an Order and if such Order is canceled, then the membership shall also stand cancelled..."* — **borderline / false positive** (cancellation coupling, not silent auto-renewal).
  2. `data_selling` (`high`, `model`, `c110`): *"engages in commercial activities and/or sales without our prior written consent such as contests, sweepstakes, barter, advertising..."* — **false positive** (user conduct restriction, not Swiggy selling data).
  3. `unilateral_change` (`medium`, `rule`, `c062`): *"We reserve the right to modify or change these Terms of Use and other Swiggy policies at any time by posting modified documents on the Platform"*
  4. `no_refunds` (`medium`, `rule`, `c222`): *"we may, charge a nominal non-refundable amount from you/Buyer as 'platform fees'..."*
  5. `content_licence_grab` (`medium`, `rule`, `c496`): *"We are either the owner of intellectual property rights or have the non-exclusive, worldwide, perpetual, irrevocable, royalty free..."* — **false positive** (Swiggy's own IP statement, not a grab of user content).
  6. `liability_limitation` (`low`, `rule`, `c139`): *"In no event shall Swiggy assume or have any responsibility or liability for any content posted..."*
  7. `penalty_fee` (`low`, `rule`, `c548`): *"The following mandatory statement: 'I swear, under penalty of perjury, that the information in the notification is accurate...'"* — **false positive** (DMCA perjury boilerplate, not a fee).
  8. `agree_by_use` (`low`, `rule`, `c145`): *"by using the Platform You acknowledge and agree that we are not responsible for the use of any personal information..."*
- **Risky clauses NOT flagged (by reading the text):**
  - **Sole-discretion account termination** (`c049`: `"We shall at times and at our sole discretion reserve the right to disable any Swiggy account..."`) — `account_termination` was not flagged at all.
  - **Exclusive jurisdiction clause** (`"exclusive jurisdiction of..."`).
  - **Broad consumer indemnification** (`"indemnify Swiggy and/or any of its officers and representatives from any cost..."`).
  - **Ban on negative statements** (section 5.1: `"You shall not make any negative, denigrating or defamatory statement(s)"` about Swiggy). Added by the human reviewer.
  - **Waiver of legal claims** (section 10: `"specifically waive any claims that you may have in this behalf under any applicable laws of India"`). Added by the human reviewer.
  - **Instamart marketplace liability disclaimer** (`c026–c028`: `"Swiggy is not acting as a 'marketplace'... not privy to the contractual relationship"`).

---

## 4. Missed Targets

- **Detector macro F1 (`0.6984` vs `0.90`):** Small real-world positive support in `test.jsonl` (10–23 positives per label) and limited training examples for euphemistic clauses (see `reports/eval_model.json` and `docs/MODEL_CARD.md`).
- **Verified cases (`9` vs `≥ 40` by 13 Dec):** Manual human review time; 16 of 25 collected CCPA orders were set aside/withdrawn during review.
- **Priority clause guidance (`7 of 8` vs `8 of 8`) & Black-box 1/175 failure:** `data_selling` lacks collected DPDP Act / Rules text (KG gap); app honestly displays the gap note instead of inventing law.

---

## 5. Bugs Found

- **None new** in the frontend after adding `web/src/app/icon.svg` in AG-8b (`0` console errors, `0` axe-core violations, `0 px` mobile overflow).
- **Model false positives & missed clauses on real-world long terms:** See Section 3 above (e.g., DMCA `"penalty of perjury"` triggering `penalty_fee`, user-conduct `"sales"` triggering `data_selling`, and missed exclusive-jurisdiction / indemnification / Swiggy sole-discretion termination clauses).

---

## 6. Not Measured (and Why)

- **Hosted Groq chat (`llm_mode: "api"`):** Requires the human's `GROQ_API_KEY` + `UNTRAP_GROQ_ZDR=1` (never stored or called from automated tests).
- **Local Ollama chat (`llm_mode: "local"`):** Disabled (`UNTRAP_OLLAMA_URL=http://127.0.0.1:1`) for deterministic benchmarking; CPU latency (~93–137 s on laptop) was already measured in CC-6 (`docs/v2/CHAT.md`).
