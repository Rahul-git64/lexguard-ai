# STATUS — Claude Code

## Earlier tasks
- CC-2…CC-5 merged (API, data, knowledge graph + guidance, case search + citation checker). CC-7 drafter
  accepted in contract 2.0.0-draft.4. Open from CC-5: the deployed API needs `model_int8.onnx` (AG-4).

## CC-6 — LLM provider layer + grounded chat (review)
**What it is:** `/chat` and `/chat/stream` are real. One page for the dean: `docs/v2/CHAT.md`.
- `backend/app/v2/llm/`: one interface, three providers: `ollama` (local, qwen3:4b, thinking off),
  `groq` and `gemini` (hosted = `llm_mode: "api"`, one provider chosen by `UNTRAP_LLM_API_PROVIDER`).
  Stdlib HTTP only (no new dependency). Keys only from env, sent in headers, never logged or stored;
  errors are reduced to a kind (`timeout`, `auth` …) and never chained. Groq counts as configured only
  with `UNTRAP_GROQ_ZDR=1`, Gemini only with `UNTRAP_GEMINI_PAID=1`. `.env.example` has names only;
  `.env` is now git-ignored. Timeouts (api 30 s, local 240 s), one retry on timeout/5xx, none on 401/429.
- No llm_mode → local if Ollama is up, else retrieval_only; never "api" unless asked. No fallback from
  one provider to another: a failure gives the retrieval_only answer.
- `backend/app/v2/chat/`: triage (`safety.py`: unsafe / off-topic / way-around / cancel / waiver),
  per-question retrieval (`retrieve.py`: ≤3 doc clauses, KG provisions/forums/deadlines/remedies/steps,
  dark patterns marked pending, ≤3 **verified** cases), prompt (`prompt.py`: document wrapped as data;
  instruction-like sentences blanked with a note), answer (`answer.py`).
- Every sentence (model text *and* the fixed lawful-options text) goes through the CC-5 checker; failing
  or unlawful-advice sentences are dropped and counted (`notes`, `metadata.sentences_dropped`). If none
  survive → retrieval_only. Streaming sends only checked sentences; tokens joined = `final.answer`.
- "Way around" / cancel / opt-out → never refused; always ends with "Your lawful options:". Unsafe =
  asking to forge/deceive/evade/harm (the asking words must come before the act, so "they sent a fake
  invoice, what can I do?" is not refused). Waiver → says we lack the law text (G12).
- Citation checker (CC-5) changes: a quotation verified verbatim is checked as one piece (references and
  numbers inside it are the source's words); nested quotation marks are handled.
- `rewrite_facts()` (drafter): behind `rephrase_facts` (default off); keeps the user's words if any number,
  id, email, new name, legal reference or quote changes, or on any failure (warning, no personal data).
- `/health`: `chat`, `drafter` ok; `llm_api` real. `/config`: `llm_modes` lists only available modes,
  `llm_api_provider`. API version string → 2.0.0-draft.4; `DraftType` now has the 5 draft.4 values.
- Per-IP limit on `/chat` (`UNTRAP_CHAT_RATE_PER_MIN`, default 20). Logs: intent, mode, provider,
  failure counts, timing. Never the question, document, answer or a key.
**Groq data terms** read (Services Agreement s.4.2: no training on inputs/outputs; Your Data page:
no retention by default except optional ≤30-day logs, ZDR in Data Controls, US storage). The DPA was not
read; the two pages word ZDR eligibility differently. Quoted/linked in CHAT.md.
**Tests:** full suite **605 passed** (72 in `tests/chat_v2`, fake provider, no network; `tests/chat_v2/redteam.yaml`
15 questions for CC-8). **qwen3:4b smoke (this laptop, CPU):** stream first token 93 s, total 135 s; plain
answer 137 s; 0 sentences dropped. Found and fixed: qwen3:4b is thinking-only, so reasoning leaked into
answers with `think=false`; now `think=true` keeps it in a separate field that is never used. A legal name
without a source marker is now dropped. Quality left for CC-8: one answer opened with a misleading "Yes".
**Contract proposals (6, against draft.4):** `ChatResponse.notes[]` + `metadata`; `refused_reason`
values; `/chat/stream` checked-token semantics; `Config.llm_api_provider`; `DraftRequest.rephrase_facts`;
429 on `/chat`.
**Fixed 6 tests** that assumed no case was verified: they now pin review states with monkeypatched
statuses / temp folders (no case data touched).

## For Antigravity
- Chat: show `notes[]` (also in the answer text), badge `metadata.mode == "retrieval_only"` as "sources
  only", and use `refused_reason`. SSE data may span several `data:` lines: join them with `\n`.
- `/config.llm_modes` is now honest: hide "Private" when `local` is absent and "Hosted" when `api` is absent.

## What the human must do
1. Merge `v2/backend`; decide the 6 CC-6 proposals.
2. Before switching on hosted chat: read Groq's DPA, turn ZDR on, then set `GROQ_API_KEY` +
   `UNTRAP_GROQ_ZDR=1` on the server (never in git). Confirm the Groq model id (`UNTRAP_GROQ_MODEL`).
3. Contract Act download (HUMAN_DOWNLOADS §2 item 4) → G12 (waiver) in CC-4b.
