# STATUS — Antigravity

## Task AG-7 — Final polish before 14 Dec review (13 Dec 2026)

### What was built
1. **Chat answer card deduplication (`ChatAnswerCard.tsx`):**
   - Strips lines in `msg.content` that duplicate `notes[]` (including `_..._` italic wrappers and `N sentence(s) removed…`) so notes appear **once**, in the Caveat margin note.
   - Strips the trailing `"Not legal advice."` line when `msg.disclaimer` is shown below, so only **one** disclaimer appears.
2. **Short company headings on cases (`utils.ts`, `CaseCard.tsx`, `cases/[caseId]/page.tsx`, `finding/[findingId]/page.tsx`):**
   - Added `extractShortCaseHeading()` matching explicit patterns only (`(operating under the brand name '<Brand>')`, `In [the] matter ... by <Company>`, `In [the] matter of <Company>` skipping descriptive titles). Shows the short name as the heading with the full official title underneath in smaller muted text. Falls back to the full title if no pattern matches.
3. **Demo documents on home page (`web/public/samples/`, `DocumentInputCard.tsx`):**
   - Copied the 3 `.txt` files from `demo_docs/` into `web/public/samples/` (originals untouched).
   - Added a compact **"Try a sample · Sample terms written for the demo"** row (*Fair streaming terms*, *Gym membership*, *BNPL loan*) that loads the clicked sample into the Paste text box.

### Verification & screenshots
- `npm run typecheck`, `npm run lint`, `npm run build` in `web/`: **PASS** (0 errors, 0 warnings).
- `npm run test:e2e` against live backend (no API key, no Ollama): **PASS** (includes check that all 3 demo sample buttons load text).
- Recaptured `home-*`, `chat-answer-*`, `cases-*`, and `case-detail-*` (light + dark, desktop + mobile) in `web/docs/screens/`.
