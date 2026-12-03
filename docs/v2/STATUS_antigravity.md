# STATUS — Antigravity

## Task AG-3b — Real legal guidance on the finding page (3 Dec 2026)

### What was built
- **OpenAPI `2.0.0-draft.3` types:** Regenerated `web/src/lib/api/schema.d.ts` via `npm run gen:types`, exported `GuidanceRemedy`, `GuidanceGuideline`, `GuidanceReference` in `web/src/lib/api/types.ts`, and removed the `ChatRequest` clauses cast in `web/src/app/report/[reportId]/chat/page.tsx`.
- **Real guidance UI (Paper & Stamp style):**
  - `web/src/components/finding/RichRefText.tsx`: converts `[NODE-ID]` markers across steps, filing instructions, cost notes, `if_signed`, `before_signing`, and negotiation tips into compact footnote links to each reference's `source_url` with its verified stamp.
  - `web/src/components/finding/LawRefCard.tsx`: adds `#law-<statute_id>` anchors for deadline links and an on-demand `"Show the exact words"` toggle when the backend supplies a quote.
  - `web/src/components/finding/ActionCard.tsx`: renders `possible_actions[].remedies`, links `deadline_provision_id` to its law card or reference URL, and highlights the matching Consumer Commission card when `claim_value_inr` is entered.
  - `web/src/components/finding/IfSignedSection.tsx`: displays `before_signing` checklist when `"Not yet"` or `"Not sure"` is selected.
  - `web/src/app/report/[reportId]/finding/[findingId]/page.tsx`: renders honest gap `note` plainly in the Laws section, renders `related_guidelines` in a visually quieter dashed block with the backend's `label` stamp, renders clause-level `steps`, and hides `"Sample data"` on guidance sections when `stub` is `false` (while keeping it on still-stubbed Cases).
- **E2E (`tests/e2e/smoke.mjs`):** Added assertions that the predatory BNPL `auto_renewal_trap` finding displays real law cards with `PENDING CHECK` stamps, official `https://` source links, and no `"Sample data"` badge in `#section-laws`, and that `data_selling` displays the honest gap note.

### Verification & screenshots
- `npm run gen:types`, `npm run typecheck`, `npm run lint`, `npm run build` in `web/`: PASS (0 errors, 0 warnings).
- `npm run test:e2e` against live `:8000` backend: PASS (all checks passed).
- Recaptured `finding-desktop.png`, `finding-mobile.png`, `finding-dark-desktop.png`, `finding-dark-mobile.png` (and full screen set) in `web/docs/screens/` using real guidance output.
