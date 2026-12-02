=== MODEL CHECK — do this before anything else ===
Required: Claude Opus 5.5 · Thinking: High
1. Reply with ONLY this line, filling in your model name:
   "MODEL CHECK — I am running as <your model name>. Required: Claude Opus 5.5, High. Please confirm the model picker shows exactly this (yes/no)."
2. Then STOP. Do not read files, plan or run commands until the human replies "yes".
3. If you are not Claude Opus 5.5, reply "MODEL MISMATCH — please switch to Claude Opus 5.5 (High) and resend this prompt" and stop.
4. If the human replies anything other than "yes", stop.
=== END MODEL CHECK ===

# Task CC-1 — v2 design (no feature code)

Repo: `C:\Untrap-main`. Create and switch to branch `v2/backend` from `master`.

Read first, fully: `docs/v2/AGENT_RULES_V2.md`, `docs/v2/PLAN.md`, `docs/v2/TASKS.md`,
`api/openapi.yaml`, `AGENTS.md`, then skim `backend/app/lexguard.py`, `backend/app/legal.py`,
`backend/app/main.py`, `data/SOURCES.md`, `docs/HANDOFF.md`.

## Context
LexGuard AI detects risky clauses in consumer contracts (LightGBM + TreeSHAP, 12 rules,
local Qwen3 via Ollama, quote verification, statute grounding, 0–100 score). The dean said it
looks like summarisation. v2 adds, for the first document type `consumer_online` (Indian app /
website terms, subscriptions, e-commerce): legal guidance per finding (law broken, what can be
filed, where, deadlines, what to do if already signed), similar real cases (RAG), a grounded
follow-up chat, and a drafter. It must be deployable. Real data only.

## Deliverables (documents and schemas only — no endpoint or feature code in this task)

1. `docs/v2/DESIGN.md` covering:
   a. **Knowledge graph**: node types (ClauseType, Provision, Statute, Regulator, Forum, Remedy,
      Deadline, Case), edges, required fields, provenance fields (`source_url`, `retrieved_on`,
      `verified`). Storage as versioned YAML/JSON under `legal/kg/` loaded into an in-memory
      graph. Map every existing consumer-relevant label and rule in `lexguard.py` to clause
      types, and list which statutes/forums each needs (as a to-collect list, not invented facts).
   b. **Case library**: layout `data/cases/<case_id>/` with `meta.json`, original file, extracted
      `text.txt`; the meta fields (title, forum, forum_type, date, citation, parties, outcome,
      penalty, statute_ids, clause_types, source_url, retrieved_on, sha256, licence_note).
   c. **Retrieval**: chunking, BM25 + small local embedding model, fusion (e.g. RRF), how a
      finding becomes a query, relevance threshold, returning verbatim passages, "no close
      match" behaviour. Fit a free hosting tier (state the RAM budget you assume).
   d. **Citation checker**: how every statute / forum / case reference in chat, guidance and
      drafts is verified against the KG and case library, and what happens on failure.
   e. **LLM provider layer**: one interface, `api` and `local` (Ollama) providers. Research
      (web) 3–4 API options that have a free or cheap tier (e.g. Gemini API, Groq, OpenRouter,
      Anthropic) and, from their official terms pages, whether prompts are retained or used for
      training on that tier. Give a table with links and a recommendation; the human decides.
   f. **Guidance generation**: what comes from the KG (deterministic) vs what the LLM may phrase.
   g. **Risks and mitigations** (invented citations, legal-advice boundary, latency, cost).
2. `docs/v2/SOURCES_V2.md` — the real-data registry to collect in CC-3:
   - Real Indian consumer-online terms (target ≥ 15 services), official URLs.
   - Real cases and orders (target ≥ 40): CCPA orders, CCI orders, NCDRC / state / district
     consumer commission judgments, relevant High Court / Supreme Court judgments, NCLAT
     appeals; plus public datasets such as Grahak-Nyay if licence allows.
   - Statute texts from official sources (India Code, Gazette, regulator sites).
   For each source: URL, what it contains, licence / terms-of-use and robots notes, how to
   obtain (direct download vs the human downloads manually), expected count. Prefer official
   government sources; do not plan to scrape sites whose terms forbid it.
3. `legal/kg/schema.json` and `data/cases/schema.json` (JSON Schema for the formats above).
4. `docs/v2/STATUS_claude_code.md` and your rows in `docs/v2/TASKS.md` (CC-1 → review).

## Rules
- No invented legal facts. Where you are unsure of a section number, forum, deadline or
  case, write it as an open item to verify, not as fact.
- Do not change `api/openapi.yaml`; propose changes in `docs/v2/CONTRACT_CHANGES.md`.
- Commit as `CC-1: v2 design docs` on `v2/backend`.
- Finish with: a short list of decisions the human must make, then
  "Task CC-1 done — please relay STATUS_claude_code.md and DESIGN.md to Claude." and stop.
