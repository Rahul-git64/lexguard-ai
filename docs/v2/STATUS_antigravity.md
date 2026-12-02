# STATUS — Antigravity

## Task AG-1 — Next.js web app on stub data (2 Dec 2026)

### What was built
- Next.js 16.5 (App Router) + TypeScript + Tailwind CSS v4 + Radix/shadcn UI in `web/`.
- Design system in `web/DESIGN_SYSTEM.md` with self-hosted `@fontsource/source-serif-4` (headings), `@fontsource/inter` (body), `@fontsource/jetbrains-mono` (quotes/IDs/placeholders), light/dark theme, and colour-blind-safe risk tokens.
- OpenAPI types generated from `api/openapi.yaml` (`2.0.0-draft.2`) via `openapi-typescript` into `web/src/lib/api/schema.d.ts`.
- Typed API client (`web/src/lib/api/client.ts`) with `NEXT_PUBLIC_API_BASE` (default `http://localhost:8000`), SSE streaming for `/api/v2/chat/stream`, `422 Refusal` handling, and automatic stub fallback (`stub: true` + visible "Sample data" badge).
- Fixtures in `web/fixtures/` using invented company `"Example Streaming Pvt Ltd"` and `"SAMPLE CASE — not a real case"`.
- All 8 routes built and linked: `/`, `/report/[reportId]`, `/report/[reportId]/finding/[findingId]`, `/report/[reportId]/cases`, `/cases/[caseId]`, `/report/[reportId]/chat` (all 4 citation chip kinds incl. `forum` → `ActionCard`), `/report/[reportId]/draft` (Beta + `.txt`/`.docx` export), `/about`, plus `error.tsx`, `not-found.tsx`, and missing-session recovery (`ReportNotFoundState`).

### How to run
```bash
cd web
npm install
npm run dev   # uses NEXT_PUBLIC_API_BASE or falls back to stub fixtures
```
Set `NEXT_PUBLIC_USE_FIXTURES=1` to force stub fixtures without calling the backend.

### Verification & screenshots
- `npm run gen:types`: PASS (0 errors, schema `2.0.0-draft.2`)
- `npm run typecheck` (`tsc --noEmit`): PASS
- `npm run lint` (`eslint .`): PASS (0 errors, 0 warnings)
- `npm run build` (`next build`): PASS
- Captured 16 desktop (`1440x900`) & mobile (`390x844`) PNGs in `web/docs/screens/`:
  `home-*`, `report-*`, `finding-*`, `cases-*`, `case-detail-*`, `chat-*`, `draft-*`, `about-*`.

### Open issues / contract questions
- `ChatRequest.document.clauses` in `api/openapi.yaml` has `items: {type: object}` without properties, so `openapi-typescript` types it as `Record<string, never>[]` (cast cleanly in client). Recommend adding `clause_id`/`text` properties in a future contract update.
- `analyzeDocument` currently sends JSON (`file_b64`); large PDFs assume backend JSON body limit allows base64-encoded files.

### What the human must do
- Review `web/docs/screens/` and `web/DESIGN_SYSTEM.md`.
- Confirm draft types (`legal_notice`, `consumer_complaint`, `negotiation_email`, `fair_clause`) with the dean before CC-7 / AG-3.
- Relay this status file to Claude Code.
