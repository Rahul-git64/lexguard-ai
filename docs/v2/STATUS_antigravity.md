# STATUS — Antigravity

## Task AG-6 — Grounded Chat page (contract `2.0.0-draft.5`, 9 Dec 2026)

### What was built
1. **Contract types, SSE streaming & storage (`web/src/lib/api/`, `web/src/lib/storage.ts`):**
   - Regenerated `schema.d.ts` for `2.0.0-draft.5` (`ChatResponse.notes`, `metadata`, `refused_reason`, `Config.llm_api_provider`, `DraftRequest.rephrase_facts`, 429).
   - Upgraded `streamChatDocument()` to join multi-line SSE `data:` blocks with `\n`, surface `"Too many questions in a minute — wait a moment."` on `429`, and fall back once to `POST /api/v2/chat` on stream error/network failure without retracting checked tokens.
   - Stored per-tab chat mode choice (`lexguard:chat_mode`) and chat history in `sessionStorage` with `"Clear chat"`.
2. **Chat page (`/report/[reportId]/chat`, `ChatModeCard.tsx`, `ChatAnswerCard.tsx`):**
   - **Privacy-first mode card** before first question (and header selector) showing only modes in `/config.llm_modes` (`api` with provider name + data terms link, `local` private model) + always `"Sources only — no AI, instant"` (omits `llm_mode`).
   - **Answer card:** Libre Baskerville markdown, mode stamp (`AI · <provider>`, `AI · private`, `Sources only`), superscript footnotes + bottom footnote list (`clause` / `statute` / `case` → `/cases/[id]` with `CHECKED BY TEAM` / `forum` with `PENDING CHECK`), Caveat margin notes (`notes[]`), calm refusal stamps (`We can't help with that`, `Ask about your document`), starter & `suggested_questions[]` chips, and `focus_finding_id` banner.
   - **Long-wait UX (10 s+):** Shows `"The private model is thinking on a laptop CPU — this can take up to 2 minutes"` only in `local` mode, or `"Still working…"` in `api` / `sources_only`, with a **Cancel** button.
3. **Small additions:**
   - **About page:** Names `llm_api_provider` with link to its data terms, explains local mode, and notes answers are checked against sources and may be shortened.
   - **Drafter Step 2:** Added `"Rephrase my facts in plain English"` (`rephrase_facts`) checkbox shown only when `/config.llm_modes` includes an AI mode.

### Verification & screenshots
- `npm run typecheck`, `npm run lint`, `npm run build` in `web/`: **PASS** (0 errors, 0 warnings).
- `npm run test:e2e` against live backend (no API key, no Ollama): **PASS** — mode card matches `/config`, Sources-only answer renders with `5` footnotes + `"Sources only"` stamp (0 Sample badges), suggested chip works, unlawful question shows `"We can't help with that"` stamp.
- Captured 12 chat screenshots (`chat-empty`, `chat-answer`, `chat-refusal` × light/dark × desktop/mobile) in `web/docs/screens/`.
