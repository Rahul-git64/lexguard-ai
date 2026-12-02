# STATUS — Antigravity

## Task AG-2 — Honest fixtures, real API wiring, polish & E2E (3 Dec 2026)

### What was built
- **Honesty fix (`web/fixtures/`):** Every fixture `LawRef` now has `verified: "pending"`. Scrubbed all realistic statute IDs, deadlines, fee slabs, helpline numbers, portal names, and case awards from fixtures; replaced with explicit `SAMPLE-*` placeholders.
- **Real API wiring (`:8000`):** Wired `/api/v2/health`, `/api/v2/config`, `/api/v2/knowledge/clause-types` (all 16 clause types), and `/api/v2/analyze`.
- **Two-step `/api/v2/analyze`:** `DocumentInputCard` calls `include_summary=false` first so `/report/[reportId]` renders immediately, then `web/src/lib/summaryQueue.ts` fetches `include_summary=true` in the background, showing `"Writing a plain-English summary…"` and persisting the result in `sessionStorage` even if the user navigates away (shows `"Summary unavailable"` on failure without blocking the report).
- **Private mode & refusals:** Private mode toggle renders only when `/api/v2/config` `llm_modes` includes `"local"`. Added friendly per-reason `422 Refusal` messages (`not_a_contract`, `prompt_injection`, `unreadable`, `too_long`, `empty`).
- **Stub badges:** Strictly driven by each response's `stub` flag — real `/analyze` reports show no sample badge while stub guidance/cases/chat/draft continue showing `"Sample data"`.
- **Finding section nav:** Added sticky desktop / compact scrollable mobile in-page nav (`Clause · Laws · What you can do · If you signed · Tips · Cases`) to `/report/[reportId]/finding/[findingId]`.
- **Playwright E2E (`tests/e2e/smoke.mjs`):** Verifies live `:8000` + `:3000` across home, Private mode visibility, 422 refusal, `demo_docs/1_fair_streaming_terms` (`.txt`/`.pdf`, score 4), `2_moderate_gym_membership` (`.txt`/`.pdf`, score 43), `3_predatory_bnpl_loan` (`.txt`/`.pdf` + printed photo OCR PNG, score 80), finding nav, stub SSE chat, draft page, and 16 clause types on `/about`.

### How to run
```powershell
# Terminal 1 (repo root):
.venv\Scripts\python.exe -m uvicorn backend.app.main:app --port 8000
# Terminal 2 (web/):
npm run dev
# E2E smoke tests (while both servers run):
npm run test:e2e
```

### Verification & screenshots
- `npm run typecheck` (`tsc --noEmit`): PASS
- `npm run lint` (`eslint .`): PASS (0 errors, 0 warnings)
- `npm run build` (`next build`): PASS
- `npm run test:e2e` against live `:8000` backend: PASS (all checks passed)
- Re-captured real-API screenshots (desktop + mobile) in `web/docs/screens/`: `report-fair-*`, `report-moderate-*`, `report-predatory-*`, `report-*`, `finding-*`, `cases-*`, `case-detail-*`, `chat-*`, `draft-*`, `home-*`, `about-*`.

### Open issues / contract questions
- Backend `/api/v2/config` currently returns `llm_modes: []` when Ollama is not running, so `include_summary=true` returns `summary.status: "failed"` as expected until CC-6 wires the LLM provider.
- Visual style tokens in `globals.css` were left untouched per instruction, ready for the upcoming restyle brief.

### What the human must do
- Review real-API screenshots in `web/docs/screens/` (`report-fair-*`, `report-moderate-*`, `report-predatory-*`, `finding-*`).
- Relay this status file to Claude Code.
