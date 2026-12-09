# STATUS — Antigravity

## Task AG-5 — Drafter page (contract `2.0.0-draft.4`, 9 Dec 2026)

### What was built
1. **Types & API client (`web/src/lib/api/`):** Regenerated `schema.d.ts` from `api/openapi.yaml` (`2.0.0-draft.4`); added `downloadDraftDocx()` (`POST /api/v2/draft/docx` handling `200`, `422` missing questions, and `501` fallback message); added `sessionStorage` persistence (`lexguard:draft:<reportId>`) in `storage.ts` (never in URLs/logs, never pre-filled with fake data).
2. **3-step branching drafter (`/report/[reportId]/draft`):**
   - **Step 1 — Choose (`DraftStepChoose.tsx`):** Shows only the 3 `ready` types from `/config` `draft_type_status` (`grievance_officer_complaint`, `legal_notice`, `consumer_complaint`), hiding `stub` types (`negotiation_email`, `fair_clause`); pre-selects `?finding=` and lets users tick multiple findings (`findings[]`).
   - **Step 2 — Your details (`DraftStepDetails.tsx`):** Probes `/api/v2/draft` first and renders only that type's `missing_fields[]` with backend `question` labels, plus `signed` (Yes/No), `claim_value_inr`, `remedy_wanted[]` checkboxes, `allow_blanks` ("Draft with blanks for anything I skip"), and **"Clear my details"** link to remove `lexguard:draft:<reportId>` from `sessionStorage`.
   - **Step 3 — Your draft (`DraftLetterView.tsx`):** Paper letter (`Libre Baskerville`) rendering `sections[]`, highlighter-pen `[PLACEHOLDERS]`, superscript footnotes (`¹ ²`) + `CardFootnotes` (`PENDING CHECK` / `CHECKED BY TEAM` + source links), Caveat `MARGIN NOTES` (`warnings[]`), single disclaimer (`draft.disclaimer || "Not legal advice — review before sending."`), and **Download Word** (sending the exact `lastDraftRequest` that produced the on-screen draft), **Copy text**, **Edit details**, and **Print**.
3. **Docker image (`deploy/requirements-api.txt`, `deploy/api.Dockerfile`):** Pinned `python-docx==1.2.0` and `lxml==6.2.1` and copied `legal/drafter/`; rebuilt `lexguard-api:latest` and confirmed `/api/v2/draft/docx` returns `200` inside the container.

### Verification & screenshots
- `npm run typecheck`, `npm run lint`, `npm run build` in `web/`: **PASS** (0 errors, 0 warnings).
- `npm run test:e2e` against the rebuilt Docker container: **PASS** — verified stub types hidden, and full `needs_details` → fill → sections + footnotes → `/api/v2/draft/docx` `200` for all 3 ready types (`10/10/11` sections, `4/5/12` footnotes).
- Captured 12 screenshots (`draft-step1/2/3` × light/dark × desktop/mobile) in `web/docs/screens/`.
