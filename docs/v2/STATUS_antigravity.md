# STATUS — Antigravity

## Task AG-3c — Shorter, easier-to-read finding page (3 Dec 2026)

### What was built
1. **Grouped Consumer Commission card (`CommissionActionCard.tsx`):** Consolidated District, State, and National Consumer Commission actions into ONE `"File a consumer complaint"` card with paper folder tabs (`District` / `State` / `National`). Opens on the level matching `claim_value_inr` when entered; otherwise opens on `District` with `"Which Commission? It depends on the amount — enter it above"` and a compact 3-row table of value ranges extracted from the guidance text. Other actions (e.g. CCPA) remain separate cards.
2. **Superscript footnotes (`RichRefText.tsx`):** Replaced raw inline `[NODE-ID]` markers with numbered superscripts (`¹ ² ³`) inside sentences and a dashed-top footnote list at the bottom of each card (`number · title · PENDING CHECK / CHECKED BY TEAM stamp · Source ↗`).
3. **Related regulator guidelines (`finding/[findingId]/page.tsx`):** Shows 2 guidelines by default with a `"Show all (n)"` / `"Show fewer"` toggle.
4. **Compact remedies (`ActionCard.tsx`, `CommissionActionCard.tsx`):** Replaced large bordered remedy boxes with a compact 2-column bulleted list.

### Verification & screenshots
- `npm run typecheck`, `npm run lint`, `npm run build` in `web/`: PASS (0 errors, 0 warnings).
- `npm run test:e2e` against live `:8000` backend: PASS (all checks passed).
- Recaptured `finding-desktop.png`, `finding-mobile.png`, `finding-dark-desktop.png`, and `finding-dark-mobile.png` in `web/docs/screens/`.
