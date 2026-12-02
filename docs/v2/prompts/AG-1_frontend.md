=== MODEL CHECK — do this before anything else ===
Required: Orchestrator (Neon)   [Gemini 4 Neon plans, Gemini 4 Hydrogen executes]
1. Reply with ONLY this line, filling in your model name:
   "MODEL CHECK — I am running as <your model name / mode>. Required: Orchestrator (Neon). Please confirm the model picker shows exactly this (yes/no)."
2. Then STOP. Do not read files, plan or run commands until the human replies "yes".
3. If the picker shows anything else, reply "MODEL MISMATCH — please switch to Orchestrator (Neon) and resend this prompt" and stop.
4. If the human replies anything other than "yes", stop.
=== END MODEL CHECK ===

# Task AG-1 — LexGuard AI web app: design system + all pages on stub data

Repo `C:\Untrap-main`. Create and switch to branch `v2/frontend` from `master`.
Read first: `docs/v2/AGENT_RULES_V2.md`, `docs/v2/PLAN.md`, `docs/v2/TASKS.md`,
`api/openapi.yaml`. You own only `web/` (and later `deploy/`). Never edit `backend/`, `api/`,
`gates/` or other agents' files.

Before writing code, produce an Implementation Plan (pages, components, data flow, folder
layout, packages) and wait for the human to approve it.

## What LexGuard AI is
A web app for people in India about to accept online terms (apps, subscriptions, e-commerce).
They paste text or upload a PDF or a photo. They get: a 0–100 risk score, the risky clauses
quoted from their document with plain-English reasons, the Indian laws involved, what they can
file and where, what to do if they already signed, similar real cases, a chat to ask follow-up
questions about their document, and drafts (complaint, legal notice, negotiation email).
Users are non-experts, often on phones. It must feel trustworthy, calm and clear — a serious
legal-help product, not a generic AI chatbot.

## Stack
Next.js (App Router, latest stable) + TypeScript + Tailwind CSS + shadcn/ui + lucide-react.
Generate API types from `../api/openapi.yaml` with `openapi-typescript`; one typed API client;
base URL from `NEXT_PUBLIC_API_BASE` (default `http://localhost:8000`).

## Data flow
- The server stores nothing. After `/api/v2/analyze`, keep the `Report` in `sessionStorage`
  (key by `report_id`) and pass the needed finding/document to later calls.
- **Stub mode:** if the backend is unreachable, or `NEXT_PUBLIC_USE_FIXTURES=1`, use fixtures in
  `web/fixtures/` built only from the contract's schemas. Fixtures must be obviously sample
  data (e.g. "SAMPLE CASE — not a real case"). Whenever data is a fixture or the response has
  `stub: true`, show a visible "Sample data" badge on that section.

## Pages (separate routes, linked — not one long page)
1. `/` Home: headline, one-sentence value, input card with tabs Paste / PDF / Photo
   (drag-and-drop, camera on mobile), "Private mode" toggle (`llm_mode=local`) with a one-line
   explanation, privacy note ("we don't store your document"), how-it-works strip.
2. `/report/[reportId]`: score dial + band label, plain-English summary (with loading state),
   findings as cards (severity, title, quote, why) each linking to its detail page; "Questions
   to ask"; a Document tab showing the clauses with risky ones highlighted and linked; buttons
   to Chat and to Cases.
3. `/report/[reportId]/finding/[findingId]`: the quote in context; why it matters; Laws (each
   `LawRef` with a verified/pending badge and source link); "What you can do" — action cards
   (forum, how to file, deadline, steps, link); a "Have you already signed?" selector that
   switches the If-signed section; negotiation tips; 3 related cases preview; CTAs "Draft a
   complaint / notice / email" and "Ask about this clause".
4. `/report/[reportId]/cases` (optionally `?finding=`) and `/cases/[caseId]`: case cards
   (title, forum, date, outcome, penalty, relevance, matched passage, source link), filters by
   forum type and year; detail page with summary and key passages. Empty state: "No close
   matches in our library" — never filler.
5. `/report/[reportId]/chat`: chat about the document using `/api/v2/chat/stream` (SSE),
   citation chips (clause / law / case) that open the cited item, suggested questions,
   `grounded=false` shown as a clear "couldn't find support for this" note, focus on a finding
   when opened from one.
6. `/report/[reportId]/draft?finding=&type=`: choose draft type, form for details (name,
   other party, dates, amount, facts), generate, show the draft with `[PLACEHOLDERS]`
   highlighted, copy / download (.txt and .docx if simple), citations listed. Label the page
   "Beta" (draft types pending confirmation).
7. `/about`: how it works (pipeline in plain words), what it can't do, privacy, disclaimer.
Global: header with logo text "LexGuard AI", breadcrumb back to the report, footer disclaimer
"Information, not legal advice", light/dark theme, error page, 404.

## Quality bar
- Distinctive, professional visual identity (typography scale, colour tokens incl. risk
  colours that also work for colour-blind users, spacing, cards); write the tokens in
  `web/DESIGN_SYSTEM.md`. Avoid stock "AI gradient" looks.
- Mobile first; WCAG AA contrast; keyboard navigable; visible focus; aria labels.
- Loading skeletons for every API call; the summary and chat may take 30–100 s on private
  mode — show progress and let the user keep reading.
- `npm run lint` and `npm run typecheck` (`tsc --noEmit`) pass; `npm run build` succeeds.
- Save a screenshot of every page (desktop and mobile) to `web/docs/screens/`.

## Finish
Update `docs/v2/STATUS_antigravity.md` (what was built, how to run, screenshots list, open
issues, contract questions) and your TASKS rows (AG-1 → review). Commit
`AG-1: web app on stub data` on `v2/frontend`. Then say
"Task AG-1 done — please relay STATUS_antigravity.md to Claude." and stop.
