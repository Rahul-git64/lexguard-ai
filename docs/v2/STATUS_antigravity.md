# STATUS — Antigravity

## Task AG-3d — Real case search UI & empty state (8 Dec 2026)

### What was built
1. **Verified `/api/v2/cases/search` & `/api/v2/cases/{id}` against real CC-5 backend:** Confirmed `stub: false`, default empty verified library returning `note: "No close matches in our library for this clause."`, and `[UNVERIFIED] ` title prefix when `LEXGUARD_INCLUDE_UNVERIFIED=1` is enabled locally.
2. **Removed `"Sample data"` badge when `stub: false`:** Driven strictly by `response.stub === true` on both `#section-cases` (finding page) and `/report/[id]/cases`.
3. **Intentional Paper & Stamp empty state:** Dashed warm-paper card showing the backend's `note` (`"No close matches in our library for this clause."`) and explaining that LexGuard only cites verified orders/judgments. Also fixed `/report/[id]/cases` without `?finding=` to query using the report's top findings instead of an empty payload.
4. **`[UNVERIFIED] ` stamp & Case Detail cleanup:** Added `parseCaseTitle` + grey `UNVERIFIED` ink stamp in `CaseCard`, finding `#section-cases`, and `/cases/[caseId]`. Removed `relevance` / `"% relevance"` completely from `/cases/[caseId]`.
5. **E2E (`tests/e2e/smoke.mjs`):** Updated `#section-cases` + direct `/api/v2/cases/search` checks to assert `stub === false` AND `(>=1 result OR "No close matches in our library for this clause.")` so tests pass both before and after human case approval.

### Verification & screenshots
- `npm run typecheck`, `npm run lint`, `npm run build` in `web/`: PASS (0 errors, 0 warnings).
- `npm run test:e2e` against live `:8000` CC-5 backend: PASS (all checks passed).
- Recaptured `finding-desktop/mobile` (light + dark) and `cases-desktop/mobile` in `web/docs/screens/`.
- Next: awaiting confirmation to proceed to **Part 2 (AG-4: deployment setup)**.
