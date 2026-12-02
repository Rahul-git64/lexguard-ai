# STATUS — Antigravity

## Task AG-2b — "Paper & Stamp" restyle (3 Dec 2026)

### What was built
- **Tokens & Themes (`web/src/app/globals.css`, `web/DESIGN_SYSTEM.md`):** Replaced tokens with Paper (light) and Night desk (dark) palettes (`--desk`, `--paper`, `--paper-warm`, `--ink`, `--ink-muted`, `--ink-faint`, `--rule`, `--pen`, `--amber-ink`, `--green-ink`, `--highlight`), square `2px` corners, paper shadows, and `3px` focus outlines.
- **Self-hosted Latin-only fonts (`web/src/app/layout.tsx`):** Swapped to `@fontsource/libre-baskerville` (`latin-400`, `latin-400-italic`, `latin-700`), `@fontsource/work-sans` (`latin-400/500/600`), `@fontsource/caveat` (`latin-600`, margin notes only), and `@fontsource/jetbrains-mono` (`latin-400` for compact IDs).
- **Shared components & stamps:** Square buttons (`--pen` primary, `--ink` strong, `1px --ink` outline, `--pen` link), paper folder tabs, underline form fields on `--paper-warm`, rotated ink stamps (`● HIGH RISK`, `▲ READ CAREFULLY`, `✓ LOOKS OKAY`, `PENDING CHECK` / `CHECKED BY TEAM` driven strictly by `LawRef.verified`), and dashed amber `Sample data` pill.
- **Page-by-page restyle (no data-flow/API/fixture changes):**
  - **Home:** Two-column hero with warm-paper input card (`Mark it up`) and tilted sample sheet (`Sample data`).
  - **Report:** Split view with marked-up Libre Baskerville sheet left (SVG underline/oval/highlighter/dotted marks matched verbatim to `finding.quote` with full-clause fallback, numbered margin circles) + rubber score stamp, `--paper-warm` summary memo, marked list, and data-driven Caveat question (`report.questions[0]`) right.
  - **Finding:** Left sticky `"ON THIS PAGE"` index (horizontal on mobile), underlined quote + shortened `finding.why` margin note, verification-stamped laws, animated red-tick action checklists, sharp signed switcher, and taped case cards.
  - **Cases, Chat, Draft, About:** Taped case cards, `--ink` + `--paper-warm` footnote memo chat (all 4 citation kinds), paper-letter draft with `--pen` underlined `[PLACEHOLDERS]`, and single-sheet About page.
- **First-view motion (`web/src/lib/useFirstView.ts`):** Stamp, pen draw, note, and tick animations play once per session view and disable under `prefers-reduced-motion`.

### Verification & screenshots
- `npm run typecheck`, `npm run lint`, `npm run build` in `web/`: PASS (0 errors, 0 warnings).
- `npm run test:e2e` against live `:8000` backend (selector-only updates for `Mark it up` / `Law & action` / `Ask about this`): PASS (all checks passed).
- Recaptured desktop (`1440x900`) & mobile (`390x844`) PNGs in `web/docs/screens/`, including Night desk (`*-dark-*`) for `home`, `report`, and `finding`.

### What the human must do
- Review Paper and Night desk screenshots in `web/docs/screens/`.
- Relay this status file to Claude Code.
