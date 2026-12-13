# STATUS — Antigravity

## Task AG-8 — Full system check & benchmark (report only, 13 Dec 2026)

### What was run
- Merged `master` first (includes commit `86a4182` with CC-11/CC-12 fixes & `tests/blackbox/REPORT.md`) into `v2/frontend`; made **zero** edits to app code (`web/src/`, `backend/`, `api/`, `legal/`, `data/`, `tests/blackbox/`).
- Wrote `tests/e2e/system_check.mjs` and `docs/v2/SYSTEM_CHECK.md`; captured desktop/mobile light/dark check screenshots in `web/docs/screens/check/`.

### Key results (`docs/v2/SYSTEM_CHECK.md`)
- **Passes:** 1-page `/analyze` median **42.9 ms** (< 1 s); browser analyze→report **194–283 ms** (text/PDF), **1,506 ms** (OCR); median API latencies: guidance **44.2 ms**, cases **44.5 ms**, draft **128.5 ms**, chat (sources-only) **597.8 ms**; API peak RSS **264 MiB** Docker / **349 MB** Windows (≤ 512 MB); citations resolving **100%** (`237/237`); chat red-team **15/15** + unlawful refusal PASS; all 3 drafter types + `python-docx` verification PASS; `0` Sample badges on live features; **`axe-core` WCAG AA: 0 violations** across all 5 routes; **0 px** mobile overflow at `390×844`; backend `pytest`: **715 passed**; web `typecheck`/`lint`/`build`/`test:e2e`: **PASS**.
- **Fails (honestly recorded):** Detector macro F1 **0.6984** vs `0.90`; verified cases **9** vs `≥ 40`; priority clause guidance **7 of 8** (`data_selling` lacks DPDP Act text); **1** console error (`/favicon.ico` 404); black-box API suite `162/175` (see `tests/blackbox/REPORT.md`).
- **Unseen real-world docs (`data/inbox/`):** Zomato (`check_1.txt`, 141 KB) → `73/100`, 9 findings; Swiggy (`check_2.txt`, 124 KB) → `70/100`, 8 findings; full downstream journey (`guidance`/`cases`/`chat`/`draft`/`.docx`) `200` on both. Both had real false positives (e.g. `"penalty of perjury"` → `penalty_fee`) and unflagged risky clauses (exclusive jurisdiction, broad indemnification, Swiggy sole-discretion termination).
- **Not measured:** Hosted Groq chat (no key), local Ollama (disabled for deterministic run).
