# LexGuard AI v2 — task board

Agents: update only the Status and Notes columns of your own rows.
Status: todo · in_progress · blocked · review · done

| ID | Owner | Task | Model · thinking | Depends on | Status | Notes |
|---|---|---|---|---|---|---|
| CC-1 | Claude Code | Design doc: KG schema, case-library schema, retrieval, citation checker, LLM provider layer, real-data source registry | Claude Opus 5.5 · High | — | review | DESIGN.md, SOURCES_V2.md, legal/kg/schema.json, data/cases/schema.json; 5 contract proposals |
| CC-2 | Claude Code | Backend v2 skeleton: all `/api/v2` endpoints per contract; `/analyze` real, others stub; contract tests | Claude Sonnet 5.5 · Medium | CC-1 | review | `/api/v2` skeleton: 4 real + 6 stub endpoints; 44 tests pass; RSS 217.5/220.4 MB |
| CC-3 | Claude Code | Collect real data: Indian app terms, CCPA/CCI orders, consumer-commission judgments, with provenance | Claude Sonnet 5.5 · Medium | CC-1 | review | 11 instruments, 25 CCPA orders (2 with meta, 23 drafts); manual downloads in HUMAN_DOWNLOADS.md; 78 tests pass; CC-3b: CASE_REVIEW.csv (25 rows) + apply script; CC-3c: 13 dark-pattern tags in legal/kg/v1/dark_patterns.yaml |
| CC-4 | Claude Code | Knowledge graph + `/findings/guidance` real | Claude Opus 5.5 · Medium | CC-1, CC-3 | review | KG v1.0.0 (79 nodes, 105 edges, 128 quoted items, lint ok); /findings/guidance real; KG_GAPS.md, KG_REVIEW.csv |
| CC-5 | Claude Code | Case library index, hybrid retrieval, citation checker, `/cases/*` real | Claude Opus 5.5 · Medium | CC-3, CC-4 | review | 849 chunks / 25 cases; BM25 + bge-small ONNX INT8 (MIT); τ 0.70; recall@5 0.66 (8 queries), 0/4 negatives return cases; /cases/* real, verified only (none verified yet → []); citations.py + 62 tests; API RSS 349 MB; 438 tests pass |
| CC-6 | Claude Code | LLM provider layer + grounded chat (`/chat`, `/chat/stream`) | Claude Opus 5.5 · Medium | CC-4, CC-5 | todo | |
| CC-7 | Claude Code | Drafter (`/draft`) — after dean confirms | Claude Opus 5.5 · Medium | CC-4, dean | review | /draft real for 3 types (specs in legal/drafter/v1, KG-quoted, citation-checked, deterministic) + /draft/docx; 5 contract proposals; 487 tests pass |
| CC-8 | Claude Code | Evaluation: retrieval relevance, citation validity, chat red-team, drafts review sheet | Claude Sonnet 5.5 · Medium | CC-5, CC-6 | todo | |
| AG-1 | Antigravity | Next.js app in `web/`: design system + all pages on stub data from the contract | Orchestrator (Neon) | contract | review | Built 8 routes, DESIGN_SYSTEM.md, OpenAPI 2.0.0-draft.2 client + fixtures, 16 screens; typecheck/lint/build pass |
| AG-2 | Antigravity | Page polish: responsive, accessible, loading/streaming states, empty/error states | Gemini 4 Neon · Medium | AG-1 | review | Honest fixtures scrubbed; finding sticky section nav; two-step analyze; 422 refusals; E2E smoke suite + real-API screenshots |
| AG-2b | Antigravity | "Paper & Stamp" restyle (Paper + Night desk themes, Libre Baskerville + Work Sans + Caveat, pen-marked document) | Orchestrator (Neon) | AG-2, brief | review | Restyled all 8 routes + components per RESTYLE_BRIEF.md; Latin-only self-hosted fonts; typecheck/lint/build/E2E pass; Paper + Night desk screens |
| AG-2c | Antigravity | Review fixes: low-risk grey vs mitigated green, mobile score-first order, hide invalid case date/0% match, pluralisation | Gemini 4 Hydrogen · Low | AG-2b | review | All 4 fixes applied; typecheck/lint/build/E2E pass; report & finding screenshots recaptured |
| AG-3 | Antigravity | Wire pages to the real API as endpoints go live; remove sample badges only when `stub` is false | Gemini 4 Neon · Medium | AG-1, CC-2 | review | Wired `/health`, `/config`, `/knowledge/clause-types` (16), `/analyze` (text/PDF/photo); response-driven `stub` badges verified live |
| AG-3b | Antigravity | Show real `/api/v2/findings/guidance` (contract 2.0.0-draft.3: gap notes, remedies, guidelines, `[NODE-ID]` refs, `before_signing`, commission highlight) | Gemini 4 Neon · Medium | AG-2c, CC-4 | review | Regenerated draft.3 types; removed chat clauses cast; real guidance UI + E2E assertions; typecheck/lint/build/E2E pass; recaptured light/dark finding screens |
| AG-3c | Antigravity | Shorter finding page: tabbed Consumer Commission card, superscript footnotes, 2-guideline default, compact 2-col remedies | Gemini 4 Neon · Medium | AG-3b | review | Added CommissionActionCard, card-scoped superscript footnotes, 2-guideline Show all toggle, compact remedies; typecheck/lint/build/E2E pass; light/dark finding screens recaptured |
| AG-3d | Antigravity | Real case search UI (`/cases/search`, `/cases/{id}`): Paper & Stamp empty state, `[UNVERIFIED]` stamp, hide relevance on detail page | Gemini 4 Neon · Medium | AG-3c, CC-5 | review | Verified real CC-5 `stub: false`; honest empty state; grey `UNVERIFIED` stamp; removed relevance on `/cases/[caseId]`; E2E asserts `stub === false` + results-or-empty-note; typecheck/lint/build/E2E pass |
| AG-4 | Antigravity | Deploy: Dockerfiles, web on Vercel, API on a free host; env config; staging URL | Gemini 4 Hydrogen · Medium | AG-3 | todo | |
| AG-5 | Antigravity | Fixes from initial review; Playwright smoke tests | Gemini 4 Hydrogen · Low/Medium | AG-4 | todo | |

Escalation: a bug stuck after two attempts → re-run that task with Claude Opus 5.5 · High or Gemini 4 Carbon · High.
