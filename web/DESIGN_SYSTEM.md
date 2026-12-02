# LexGuard AI v2 — Design System

LexGuard AI is a legal-help product for everyday consumers in India reviewing online terms, subscriptions, and e-commerce contracts. The visual system is designed to feel calm, authoritative, and clear — avoiding generic "AI gradient" aesthetics and prioritizing readability on mobile screens.

---

## 1. Typography (Self-Hosted, Zero Remote Fonts)

All fonts are bundled locally via `@fontsource/*` packages (no Google Fonts or external CDNs):

| Role | Package | CSS Token | Weights | Usage |
|---|---|---|---|---|
| **Headings** | `@fontsource/source-serif-4` | `--font-serif` | 600, 700 | Page titles, report headings, legal section headers (`h1`, `h2`) — gives a measured, legal-editorial authority. |
| **UI & Body** | `@fontsource/inter` | `--font-sans` | 400, 500, 600, 700 | Body prose, form controls, navigation, cards, explanations — chosen for legibility on mobile and dense guidance lists. |
| **Code & Evidence** | `@fontsource/jetbrains-mono` | `--font-mono` | 400, 500 | Verbatim clause quotes, risk scores, statute/provision IDs (`CPA-2019-s2-46`), and `[PLACEHOLDERS]` in drafts. |

### Type Scale & Reading Measure
- Body prose max-width: `72ch`–`75ch` (`max-w-prose`) for comfortable reading.
- Base body size: `16px` (`1rem`), line-height `1.6`.
- Page titles (`h1`): `clamp(1.75rem, 2.5vw, 2.25rem)`, `line-height: 1.2`, `-0.02em` tracking.
- Section titles (`h2`): `1.375rem` (`22px`), `line-height: 1.3`.

---

## 2. Colour Tokens (Light & Dark Modes)

One warm neutral palette + one civic-indigo accent + a separate colour-blind-safe risk scale. All foreground/background pairs meet **WCAG AA (≥ 4.5:1)** contrast.

### Light Mode (Default)
| Token | Hex | Usage |
|---|---|---|
| `--bg` | `#FAF9F6` | Page canvas (warm legal paper ivory) |
| `--surface` | `#FFFFFF` | Elevated cards, inputs, drawers |
| `--surface-muted` | `#F2EFE9` | Subtle panels, clause context, table headers |
| `--border` | `#DFDBD2` | Hairline borders & card dividers |
| `--ink` | `#181C24` | Primary text |
| `--ink-muted` | `#525A69` | Secondary labels, metadata |
| `--accent` | `#1E3A5F` | Civic indigo — primary buttons, links, active tabs |
| `--accent-fg` | `#FFFFFF` | Text on accent |
| `--accent-soft` | `#EBF1F7` | Focus highlights, active finding tint |

### Dark Mode (`.dark`)
| Token | Hex | Usage |
|---|---|---|
| `--bg` | `#0F131A` | Deep slate canvas |
| `--surface` | `#161B24` | Cards, inputs, drawers |
| `--surface-muted` | `#1E2532` | Subtle panels, clause context |
| `--border` | `#2B3547` | Hairline borders |
| `--ink` | `#F1F3F7` | Primary text |
| `--ink-muted` | `#9CA6B8` | Secondary labels, metadata |
| `--accent` | `#60A5FA` | Accessible sky-indigo accent |
| `--accent-fg` | `#0B1220` | Text on accent |
| `--accent-soft` | `#1B2A42` | Focus highlights, active finding tint |

---

## 3. Colour-Blind-Safe Risk & Severity Scale

Risk and severity are **never communicated by colour alone**. Every indicator pairs colour with a distinct `lucide-react` icon and explicit text label.

| Severity / Band | Light Ink / Bg / Border | Dark Ink / Bg / Border | Icon | Label |
|---|---|---|---|---|
| `low` / `looks_okay` | `#14532D` / `#ECFDF5` / `#86EFAC` | `#86EFAC` / `#0D2818` / `#166534` | `CheckCircle2` | Low risk / Looks okay |
| `medium` / `read_carefully` | `#92400E` / `#FFFBEB` / `#FCD34D` | `#FCD34D` / `#2A1D0B` / `#92400E` | `AlertTriangle` | Medium risk / Read carefully |
| `high` / `think_twice` | `#991B1B` / `#FEF2F2` / `#FCA5A5` | `#FCA5A5` / `#2D1215` / `#991B1B` | `ShieldAlert` | High risk / Think twice |

---

## 4. Trust, Verification & Sample Badges

- **Sample Data Badge:** Displayed whenever `stub: true` or fixtures are active. Uses a dashed border (`border-dashed`), muted amber-slate tint, `FlaskConical` icon, and text `"Sample data"`.
- **Law Verification Badge (`LawRef.verified`):**
  - `checked_by_lawyer` → Emerald pill + `ShieldCheck` ("Verified by lawyer")
  - `checked_by_team` → Indigo pill + `Check` ("Checked by team")
  - `pending` → Neutral dashed pill + `Clock` ("Verification pending")
- **Beta Badge (Drafter):** Indigo-outlined pill `"Beta — draft types pending confirmation"`.

---

## 5. Layout, Spacing & Accessibility

- **8px Spacing Grid:** Standard padding/gaps use multiples of `4px`/`8px` (`p-4`, `p-6`, `gap-4`, `gap-6`, `space-y-8`).
- **Max Container Width:** `max-w-5xl` (`1024px`) centered with `px-4 sm:px-6`.
- **Mobile-First:** Single-column stacked layouts on `< 768px`, touch targets `≥ 44px` height, mobile camera capture (`capture="environment"`) on the Photo tab.
- **Keyboard & Motion:** Visible `2px` `--accent` focus-visible outline on all interactive elements; `prefers-reduced-motion` disables transitions and gauge animations.
