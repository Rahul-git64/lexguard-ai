# STATUS — Antigravity

## Task AG-8b — System check follow-ups (13 Dec 2026)

### What was done
1. **Live black-box re-run (`tests/blackbox` against `http://127.0.0.1:8000`, post CC-12):** **174 passed, 1 failed** (96.07 s). The sole failure is `test_guidance_shape_and_law_with_source_link[data]` (`data_selling` has no DPDP law collected yet, a known gap). Updated `docs/v2/SYSTEM_CHECK.md`.
2. **Unseen real-world documents (`data/inbox/check_1.txt` Zomato & `check_2.txt` Swiggy):** Added Section 3 ("Unseen Documents") in `docs/v2/SYSTEM_CHECK.md` with exact score, band (`think_twice` on both), every finding (`9` on Zomato `73/100`, `8` on Swiggy `70/100`), observed false positives (e.g. `"penalty of perjury"` → `penalty_fee`, user-conduct `"sales"` → `data_selling`), and risky clauses NOT flagged (exclusive jurisdiction, broad indemnification, Zomato credit forfeiture, Swiggy sole-discretion termination & marketplace disclaimer).
3. **Favicon fix (`web/src/app/icon.svg`):** Added minimal Paper & Stamp SVG icon so the sole `/favicon.ico` 404 console error is gone. Re-ran `typecheck`, `lint`, `build`, and Playwright console check → **0 console errors** (`Pass`).

### Headline status (`docs/v2/SYSTEM_CHECK.md`)
- **Passes:** Latency (`42.9 ms` analyze), RSS (`264 MiB` Docker / `349 MB` Windows), citations `100%`, red-team `15/15`, drafter + `.docx`, `0` Sample badges, `axe-core` `0` violations, `0` console errors, `0 px` mobile overflow, `715` backend pytest, web checks PASS.
- **Known fails (recorded honestly):** Macro F1 `0.6984` vs `0.90`; `9` verified cases vs `≥ 40`; `7/8` priority guidance & `174/175` black-box (known `data_selling` DPDP gap).
