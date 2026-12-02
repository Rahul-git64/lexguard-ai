# LexGuard AI v2 — "Paper & Stamp" Design System

LexGuard AI treats the user's contract as a physical sheet of paper marked up by a careful friend with a law degree: red-pen underlines, ovals and highlighters on risky clauses, numbered margin marks, short handwritten margin notes, and a rubber-stamp verdict.

---

## 1. Typography (Self-Hosted, Latin Subsets Only)

All fonts are bundled locally via `@fontsource/*` (`latin` subset CSS files only):

| Role | Package & Weights | CSS Token | Usage |
|---|---|---|---|
| **Headings & Document Clauses** | `@fontsource/libre-baskerville` (`400`, `400-italic`, `700`) | `--font-serif` | Page titles, marked-up document text, plain-English memos, legal letter previews |
| **UI & Controls** | `@fontsource/work-sans` (`400`, `500`, `600`) | `--font-sans` | Buttons, tabs, forms, guidance checklists, uppercase labels (`12px`, `0.14em` tracking) |
| **Margin Notes Only** | `@fontsource/caveat` (`600`) | `--font-hand` | Subtle `-2°` margin annotations (`--pen`). Never holds essential info absent from normal text |
| **Compact Technical IDs** | `@fontsource/jetbrains-mono` (`400`) | `--font-mono` | Statute/clause IDs when shown as technical tags |

---

## 2. Colour Tokens (Paper & Night Desk Themes)

All foreground/background pairs meet **WCAG AA (≥ 4.5:1)** contrast.

| Token | Paper (Light, Default) | Night desk (Dark) | Role |
|---|---|---|---|
| `--desk` | `#E9E4DA` | `#1C1915` | Page background |
| `--paper` | `#FFFEFB` | `#2A2621` | Sheets, cards |
| `--paper-warm` | `#FBF6EA` | `#322D27` | Memo notes, form field fills |
| `--paper-tab` | `#F1E7CF` | `#3D3730` | Top strip on memo cards |
| `--paper-muted` | `#F3EEE5` | `#24201B` | Inactive folder tabs, disabled fills |
| `--ink` | `#1F1B16` | `#F4EDE1` | Primary text, strong buttons, focus rings |
| `--ink-muted` | `#4E463C` | `#D9D0C1` | Secondary prose |
| `--ink-faint` | `#6B6052` | `#A99F90` | Uppercase labels, clause markers |
| `--rule` | `#D5CCBC` | `#4A433A` | Rules, borders, paper bottom edges |
| `--pen` | `#9F1D1D` | `#F27C6B` | High-risk marks, primary CTA, links |
| `--amber-ink` | `#8A6D1F` | `#E2B857` | Medium-risk stamps & pending verification |
| `--green-ink` | `#2F5D3A` | `#8CC79A` | Looks okay & verified stamps |
| `--highlight` | `#F6E3A8` | `rgba(226, 184, 87, 0.30)` | Medium-risk clause highlighter |

---

## 3. Shapes, Stamps & Pen Marks

- **Square corners (`2px` max radius):** Paper cards use `--paper` + `box-shadow: 0 2px 0 var(--rule)`. Floating sheets and score cards use `0 10px 24px rgba(60, 45, 20, 0.12)`. Zero gradients or left-border accent bars.
- **Buttons:** Primary (`--pen` bg, kept to primary actions), Strong (`--ink` bg), Secondary (`1px solid var(--ink)` outline), Text link (`--pen` underlined). Keyboard focus is a crisp `3px solid var(--ink)` outline with `3px` offset.
- **Tabs:** Paper folder tabs where the active tab joins the sheet below (`border-b-[var(--paper)]`).
- **Inputs:** Underline form-field style (`border-b-2 border-[var(--ink)]` on `--paper-warm`).
- **Ink Stamps (colour-blind-safe):** Bordered, uppercase, letter-spaced, slightly rotated with both shape and label:
  - `● HIGH RISK` / `● THINK TWICE` (`--pen`)
  - `▲ READ CAREFULLY` / `▲ MEDIUM RISK` (`--amber-ink`)
  - `✓ LOOKS OKAY` / `✓ LOW RISK` (`--green-ink`)
  - Verification stamps (driven strictly by `LawRef.verified`): `PENDING CHECK` (amber), `CHECKED BY TEAM` / `VERIFIED BY LAWYER` (green).
  - `"Sample data"` pill: dashed amber border (`--amber-ink` / `--amber-bg`).
- **Clause Marks:** High-risk uses an SVG red-pen underline or red oval over the matched verbatim quote (falling back to the whole clause if an exact substring isn't matched); medium-risk uses `--highlight`; mitigated uses a dotted green underline. Numbered pen circles in the margin link to finding cards.

---

## 4. Purposeful First-View Motion

- Rubber score stamp (`0.55s`), SVG pen underline draw (`1s`), Caveat margin note settle (`0.5s`), and red checkbox ticks (`0.4s`) play **once** on first view (`useFirstView` via `sessionStorage`), never on re-renders.
- All motion is disabled under `@media (prefers-reduced-motion: reduce)`.
