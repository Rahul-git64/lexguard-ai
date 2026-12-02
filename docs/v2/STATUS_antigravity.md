# STATUS — Antigravity

## Task AG-2c — Review fixes (3 Dec 2026)

### What was fixed
1. **Mark colours (`MarkedDocumentSheet.tsx`, `FindingCard.tsx`, `report/[reportId]/page.tsx`):** Green dotted underline & green margin circle now apply ONLY when `finding.mitigated` is true. Low-severity unmitigated findings use a neutral grey dotted underline (`--ink-faint`) and grey margin circle. Updated document legend to match.
2. **Mobile report order (`report/[reportId]/page.tsx`):** On `< 768px` (`md`), the score stamp card and plain-English summary memo appear before the marked-up document sheet (`order-1 md:order-2` vs `order-2 md:order-1`). Desktop layout unchanged.
3. **Hide invalid case metadata (`utils.ts`, `CaseCard.tsx`, `cases/[caseId]/page.tsx`, `finding/[findingId]/page.tsx`):** Added `formatValidCaseDate` to hide empty, unparsable, or pre-1990 dates (e.g. `1 Jan 1970`), and hid `x% match` / `x% relevance` when `relevance <= 0` or missing.
4. **Pluralisation (`report/[reportId]/page.tsx`):** Fixed singular/plural forms for `"1 page"`, `"1 clause"`, and `"1 marked clause"`.

### Verification
- `npm run typecheck`, `npm run lint`, `npm run build` in `web/`: PASS (0 errors, 0 warnings).
- `npm run test:e2e` against live `:8000` backend: PASS (all checks passed).
- Recaptured `report-desktop.png`, `report-mobile.png`, and `finding-desktop.png` (along with the full screenshot set) in `web/docs/screens/`.
