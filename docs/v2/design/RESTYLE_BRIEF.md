# Restyle brief — "Paper & Stamp" (chosen 3 Dec 2026)

Reference mockups (HTML, open in a browser for layout and markup; the `{{…}}`/`sc-for` bits are
mockup-tool syntax — read past them): `docs/v2/design/E_home.html`, `E_report.html`,
`E_finding.html`, `E_components.html`.

## Idea
The user's document is treated as a real sheet of paper, and LexGuard marks it up like a careful
friend with a law degree: red pen underlines, circles and strike-throughs on risky clauses,
short handwritten margin notes, and a rubber-stamp verdict. Everything else stays quiet and
readable so the marks carry the meaning.

## Tokens (light = default "Paper", dark = "Night desk")
| Token | Paper | Night desk |
|---|---|---|
| --desk (page bg) | #E9E4DA | #1C1915 |
| --paper (cards, sheets) | #FFFEFB | #2A2621 |
| --paper-warm (notes, summary) | #FBF6EA | #322D27 |
| --ink (text) | #1F1B16 | #F4EDE1 |
| --ink-muted | #4E463C | #D9D0C1 |
| --ink-faint (labels) | #6B6052 | #A99F90 |
| --rule (lines, borders) | #D5CCBC | #4A433A |
| --pen (high risk, primary action) | #9F1D1D | #F27C6B |
| --amber-ink (medium) | #8A6D1F | #E2B857 |
| --green-ink (looks okay, checked) | #2F5D3A | #8CC79A |
| --highlight (medium highlighter) | #F6E3A8 | rgba(226,184,87,.3) |
Check every text/background pair for WCAG AA in both themes; adjust shades (not hues) if one fails.

## Type
- Headings and document text: Libre Baskerville (400, 400 italic, 700) — self-hosted via @fontsource.
- UI text: Work Sans (400/500/600). Labels: 12px, letter-spacing .14em, uppercase, --ink-faint.
- Margin notes ONLY: Caveat 600, --pen, rotated about -2°. Max one or two per screen; never for
  essential information that isn't also shown in normal text (screen readers, legibility).
- Replace Source Serif 4 / Inter / JetBrains Mono. Keep a mono only if truly needed (ids).

## Shapes and components
- Square corners (2px radius max). Paper elements: --paper bg + `box-shadow: 0 2px 0 var(--rule)`;
  floating sheets/score card: `0 10px 24px rgba(60,45,20,.12)`. No left-border accent cards, no gradients.
- Buttons: primary = --pen bg, white text (one per screen); strong = --ink bg; secondary = 1px --ink
  outline; text link = --pen underlined. Visible focus: 3px --ink outline, 3px offset.
- Tabs: paper folder tabs (active tab joins the sheet below it).
- Inputs: underline form-field style on --paper-warm, label above.
- Severity badges = ink stamps: bordered, uppercase, letter-spaced, slightly rotated, each with a
  shape (● high, ▲ medium, ✓ looks okay) plus the word. Verification: PENDING CHECK (amber) /
  CHECKED BY TEAM (green). "Sample data" = dashed amber pill (keep the stub-driven logic).
- Score = rubber stamp ("74 / 100" + band word) with a stamp-in animation.
- Marks on clauses: high = red underline drawn with an SVG path (draw-in animation) or a red
  oval; medium = highlighter; mitigated = dotted underline. Numbered pen circles in the margin
  link each mark to its finding card.
- Chat: user bubble = --ink block; assistant = memo note on --paper-warm with a tab strip on top;
  citations are superscript footnotes with a footnote line under the answer; tap opens the drawer.
- Case cards: paper with a small grey "tape" strip on top. Steps: checkbox list with red ticks.
- Finding page: left "On this page" index (sticky on desktop, horizontal scroller on mobile).

## Motion (subtle, purposeful)
- Stamp lands (0.55s), pen marks draw in (≈1s), margin notes fade/settle, ticks draw in — on first
  view of a report/finding only, not on every re-render. All motion off under prefers-reduced-motion.
- No looping animation on content pages.

## Page mapping
Home → E_home · Report → E_report (marked-up document left, stamp + plain-English note + marked
list right) · Finding → E_finding · Cases / case detail → paper cards with tape · Chat → memo
style · Draft → the draft renders as a paper letter with [PLACEHOLDERS] as handwritten-style blanks
underlined in --pen · About → a single long paper sheet.
Mobile: the sheet goes full width; the right column stacks under it; margin numbers move inline.
