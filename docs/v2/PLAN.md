# LexGuard AI v2 — plan (owner: human)

## Why v2
Dean's feedback (2 Dec 2026): the current output looks like summarisation that any chatbot can
do. v2 must tell users what they can do: which law is broken, what can be filed and where,
similar real cases, what to do if already signed, a follow-up chat, and a document drafter.
This delivers the "RAG + Knowledge Graph" half of the project title.

## Decisions
| Topic | Decision |
|---|---|
| First document type | `consumer_online`: app / website terms, subscriptions, e-commerce (India). Rental is next. |
| Data | Real documents and real cases only for anything shown as real, with source + date + hash. |
| Deployment | Must be deployable. Detection on our server; chat and drafting via an LLM API with no data retention, plus a "private mode" using local Ollama. Server stores nothing. |
| Frontend | New multi-page Next.js app in `web/`; each feature on its own page, linked (branching), not one long page. |
| Drafter | Draft types are provisional until the dean confirms the method. |

## Pages
Home/Upload → Report → Finding detail (law, what to file, if signed) → Similar cases → Case detail;
Report/Finding → Ask about this document (chat); Finding → Drafter; About / How it works.

## Architecture additions
- Knowledge graph (`legal/kg/`): clause_type → statute → forum → remedy → deadline → case.
- Case library (`data/cases/`): real judgments and regulator orders with metadata; hybrid
  retrieval (BM25 + embeddings), verbatim matched passages.
- Citation checker: every legal reference in any output must exist in the KG or case library.
- LLM provider layer: `api` or `local` (Ollama), chosen per request.

## Timeline
| Date | Claude Code | Antigravity |
|---|---|---|
| 3 Dec | CC-1 design, CC-2 backend skeleton | AG-1 design system + pages on stub data |
| 4–5 Dec | CC-3 real data, CC-4 knowledge graph | AG-1/AG-2 all pages |
| 6–7 Dec | CC-5 case retrieval + citation checker, CC-6 chat | AG-3 wire to real API |
| 8 Dec | CC-7 drafter | AG-4 deploy to staging |
| 9 Dec | CC-8 evaluation | AG-5 fixes · initial review |
| 10–13 Dec | dean's changes, report and slides | polish |
| 14 Dec | review | |
