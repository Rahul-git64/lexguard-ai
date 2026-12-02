# LexGuard AI v2 — design (CC-1)

Status: draft for human review · Author: Claude Code · Date: 2026-12-02 · Branch `v2/backend`

Scope: document type `consumer_online` (Indian app / website terms, subscriptions,
e-commerce). This document designs the data and services behind `api/openapi.yaml`. It adds
no endpoint code. **Every legal fact named here is a to-collect / to-verify item, not a
claim.** Statute sections, forums, deadlines and cases enter the product only after CC-3/CC-4
collect them from an official source, with provenance.

---

## 0. Overview

```
document ─► /analyze (existing pipeline: guardrails → clause split → LightGBM+TreeSHAP + 12 rules
            → safeguard check → quote verification → score)          ── unchanged in v2
                 │ findings (clause_type, quote, clause_id)
                 ▼
 ┌──────────── Knowledge graph (legal/kg/, in-memory) ────────────┐
 │ ClauseType → Provision → Statute → Regulator                   │──► /findings/guidance
 │      Provision → Forum → Remedy, Deadline;  Case → Provision    │      (deterministic)
 └────────────────────────────────────────────────────────────────┘
                 │ statute_ids, clause_type, quote
                 ▼
 Case library (data/cases/) ─► chunk index (BM25 + small embeddings, RRF) ─► /cases/search, /cases/{id}
                 │ verbatim passages, case ids
                 ▼
 LLM provider layer (api | local) ─► /chat, /chat/stream, /draft ─► Citation checker ─► response
```

The LLM never decides *what* the law is. It only phrases content that the KG and the case
library have already selected, and the citation checker enforces this on every output.

---

## 1a. Knowledge graph

### Storage

- Versioned files under `legal/kg/v1/`, one YAML file per node type plus one edges file:
  `clause_types.yaml`, `provisions.yaml`, `statutes.yaml`, `regulators.yaml`, `forums.yaml`,
  `remedies.yaml`, `deadlines.yaml`, `edges.yaml`. Case nodes are not stored here. They are
  generated at load time from `data/cases/*/meta.json`, so there is a single source of truth.
- `legal/kg/schema.json` (JSON Schema, draft 2020-12) validates every file. A loader
  (`backend/app/kg/load.py`, CC-4) builds an in-memory graph: dicts of nodes keyed by id,
  plus forward and reverse adjacency lists by edge type. It is small (hundreds of nodes), so
  no graph database is needed. Load takes under 1 s and under 10 MB of RAM.
- Loading fails fast if an id is duplicated, an edge points to a missing node, a
  `source_url` is missing, or a node referenced by a guidance template is missing.
- `legal/kg/VERSION` and a `CHANGELOG.md` record each content change. `/api/v2/health`
  reports the KG version.
- The existing `legal/statutes/` (Phase 3 statute YAMLs) and `backend/app/legal.py` are
  migrated into `statutes.yaml` / `provisions.yaml`. IDs are kept (e.g. `RBI-EMANDATE-2026`)
  so v1 and v2 agree.

### Provenance (every node, and every edge that asserts a legal relationship)

| Field | Meaning |
|---|---|
| `source_url` | Official page or PDF the fact was read from (India Code, Gazette, regulator site, court site) |
| `retrieved_on` | ISO date the source was read |
| `sha256` | Hash of the saved source file, when one is saved under `legal/sources/` |
| `verified` | `pending` · `checked_by_team` · `checked_by_lawyer` (same enum as `LawRef.verified`) |
| `verified_by`, `verified_on` | Filled by a human only. Agents leave `verified_by: "PENDING"` |
| `quote` | Optional short verbatim extract from the source supporting the node or edge |
| `notes` | Open questions, e.g. "pecuniary limits revised by 2021 rules — confirm" |

The UI shows `verified` on every law reference. Nothing is labelled "checked" unless a human
set it.

### Node types and required fields

| Node | Required fields | Notes |
|---|---|---|
| `ClauseType` | `id`, `name`, `description`, `detectors[]` (model label and/or rule ids), `severity_default` | The ids are what `Finding.clause_type` carries |
| `Statute` | `id`, `name`, `short_name`, `year`, `kind` (act · rules · regulation · guidelines · circular · framework), `jurisdiction` (india · state:<name>), `status` (in_force · repealed · partly_in_force), + provenance | e.g. Consumer Protection Act, 2019 |
| `Provision` | `id`, `statute_id`, `ref` (e.g. "Section 2(46)"), `title`, `plain_english`, + provenance with `quote` | The unit a `LawRef` points to |
| `Regulator` | `id`, `name`, `kind` (authority · regulator · ministry), `site_url`, + provenance | e.g. CCPA, RBI, Data Protection Board |
| `Forum` | `id`, `name`, `forum_type` (consumer_commission · regulator_complaint · ombudsman · grievance_officer · helpline · court · tribunal), `how_to_file`, `link`, `level` (district · state · national · n/a), + provenance | `forum_id` in `Guidance.possible_actions` |
| `Remedy` | `id`, `name`, `plain_english`, + provenance | e.g. refund, compensation, declaring a term void |
| `Deadline` | `id`, `description`, `period` (ISO 8601 duration or null), `from_event`, `provision_id`, + provenance | Shown only if its provision is present |
| `Case` | Derived from `data/cases/<id>/meta.json` (§1b) | Read-only in the KG |

### Edges (`edges.yaml`: `{from, rel, to, conditions?, provenance}`)

| rel | from → to | Meaning |
|---|---|---|
| `MAY_ENGAGE` | ClauseType → Provision | This kind of clause may engage this provision (the core legal mapping; needs provenance) |
| `PART_OF` | Provision → Statute | |
| `ADMINISTERED_BY` | Statute → Regulator | |
| `ENFORCED_IN` | Provision → Forum | Where a complaint about this provision can be taken |
| `CAN_ORDER` | Forum → Remedy | |
| `SUBJECT_TO` | Forum → Deadline | |
| `DEFINED_BY` | Deadline → Provision | |
| `DECIDED_BY` | Case → Forum | From case meta |
| `APPLIES` | Case → Provision | From case meta `statute_ids` / `provision_ids` |
| `CONCERNS` | Case → ClauseType | From case meta `clause_types` |
| `SUPERSEDES` | Statute → Statute | e.g. the 2026 e-mandate framework consolidating earlier circulars |

`conditions` restrict an edge, for example `{payment_method: e_mandate}`,
`{state: "Tamil Nadu"}`, `{tenancy: true}` or `{claim_value_band: district}`. The guidance
engine (§1f) evaluates them against what it knows. An unknown condition is shown as "depends
on …". It is never guessed.

### Map: existing labels and rules → clause types

Model labels (4) and rules (12) in `backend/app/lexguard.py` map to 13 clause types.
`deposit_forfeit` folds into `hidden_non_refundable_deposit`, and `one_sided_arbitrator` is
a stronger signal of `forced_arbitration`. It stays its own type because its legal hooks
differ.

| ClauseType id | Detected by | In `consumer_online` scope? |
|---|---|---|
| `auto_renewal_trap` | model label `auto_renewal_trap` | yes |
| `price_increase_on_renewal` | rule `price_increase` | yes |
| `data_selling` | model label `data_selling` | yes |
| `forced_arbitration` | model label `forced_arbitration` | yes |
| `one_sided_arbitrator` | rule `one_sided_arbitrator` | yes |
| `class_action_waiver` | rule `class_waiver` | yes |
| `unilateral_change` | rule `unilateral_change` | yes |
| `account_termination` | rule `account_termination` | yes |
| `no_refunds` | rule `no_refunds` | yes |
| `virtual_currency_forfeiture` | rule `virtual_currency` | yes |
| `content_licence_grab` | rule `content_license` | yes |
| `liability_limitation` | rule `liability_limit` | yes |
| `agree_by_use` | rule `agree_by_using` | yes |
| `penalty_fee` | rule `penalty_fee` | yes |
| `hidden_non_refundable_deposit` | model label + rule `deposit_forfeit` | partly (device or service deposits); mainly rental, which comes next |

### To-collect list per clause type (open items — nothing below is asserted as law)

Each row lists **candidate** sources that CC-3/CC-4 must open, read and quote before
creating any node. Section numbers in brackets are leads to check, not facts.

| ClauseType | Candidate statutes / instruments to read | Candidate forums / regulators to confirm |
|---|---|---|
| auto_renewal_trap, price_increase_on_renewal | CPA 2019 (definitions of unfair trade practice and unfair contract; lead: s.2(47), s.2(46)); CCPA Guidelines for Prevention and Regulation of Dark Patterns, 2023 (subscription trap; drip pricing); Consumer Protection (E-Commerce) Rules, 2020; RBI Digital Payments – E-mandate Framework, 2026 (already `RBI-EMANDATE-2026`) | District / State / National Consumer Commission (e-Daakhil / e-Jagriti filing); CCPA (complaint route via National Consumer Helpline — confirm); RBI Integrated Ombudsman Scheme (confirm current scheme and scope for e-mandate disputes); bank / payment app grievance process |
| data_selling | DPDP Act, 2023 (lead: s.6 consent, s.8 duties); DPDP Rules (confirm notification date and which provisions are in force); IT Act, 2000 s.43A and SPDI Rules, 2011 (confirm status after DPDP commencement) | Data Protection Board of India (confirm whether operational and how to file); company grievance officer (IT Rules / E-Commerce Rules); Consumer Commission where an unfair trade practice is alleged |
| forced_arbitration, one_sided_arbitrator, class_action_waiver | Arbitration and Conciliation Act, 1996 (lead: s.12(5) + Seventh Schedule; s.8); CPA 2019 (consumer remedies additional to other laws — lead: s.100); Indian Contract Act, 1872 (lead: s.28 agreements in restraint of legal proceedings); Supreme Court judgments on consumer disputes vs arbitration and on unilateral appointment (leads only: Emaar MGF v. Aftab Singh; Perkins Eastman v. HSCC; TRF v. Energo; the 2024 Constitution Bench in CORE v. ECI-SPIC-SMO-MCML — all to be confirmed from official copies) | Consumer Commissions; High Court (s.11/s.14 arbitration applications — informational only) |
| unilateral_change, account_termination, no_refunds, liability_limitation, agree_by_use, penalty_fee | CPA 2019 (unfair contract definition; power of State and National Commissions to declare unfair contract terms void — lead: s.49(2), s.59(2)); Indian Contract Act, 1872 (lead: s.23, s.74); E-Commerce Rules, 2020 (refund and grievance duties) | Consumer Commissions; e-commerce grievance officer; National Consumer Helpline (pre-litigation) |
| virtual_currency_forfeiture | CPA 2019 (unfair trade practice / unfair contract); E-Commerce Rules, 2020; confirm whether any RBI rules on prepaid instruments apply (likely not to in-game currency — verify, otherwise omit) | Consumer Commissions; platform grievance officer |
| content_licence_grab | Copyright Act, 1957 (lead: s.19 assignment formalities, s.30 licences) — relevance to be judged by a human; may end up "no specific consumer remedy" | Consumer Commission only if framed as unfair contract; otherwise state "no clear forum" |
| hidden_non_refundable_deposit | Indian Contract Act, 1872 (lead: s.74); CPA 2019 (unfair contract); state rent laws for rental (out of scope for `consumer_online`) | Consumer Commissions; for tenancy, Rent Authority / Rent Court (rental phase) |

Cross-cutting items to confirm: Consumer Commission pecuniary limits (lead: the 2021
Consumer Protection (Jurisdiction) Rules), the limitation period (lead: CPA 2019 s.69), the
fee schedule, the e-Daakhil / e-Jagriti filing route, and the National Consumer Helpline
contact details.

---

## 1b. Case library

### Layout

```
data/cases/
  schema.json                    # JSON Schema for meta.json (this task)
  INDEX.csv                      # one row per case: case_id, title, forum, date, sha256, status
  <case_id>/
    meta.json                    # metadata (schema below)
    original.<pdf|html>          # the file exactly as downloaded (not modified)
    text.txt                     # extracted plain text (UTF-8), the only text the retriever sees
    extraction.json              # extractor name/version, pages, OCR used?, char count
```

- `case_id` is a lowercase slug: `<forum_code>-<yyyy>-<short-party-slug>[-n]`, for example
  `ccpa-2026-<party>`. It is unique and never reused.
- Large originals (over 5 MB) may be git-ignored. `meta.json` keeps the `sha256` and
  `source_url`, so anyone can re-download the file and check it.
- `text.txt` is regenerated from `original.*` by a script (`scripts/v2/extract_case_text.py`,
  CC-3) and never hand-edited. Hand-written summaries live only in `meta.summary` and are
  marked `summary_author: "human" | "llm_draft_reviewed"`.

### `meta.json` fields

| Field | Type | Required | Notes |
|---|---|---|---|
| `case_id` | string | yes | as above |
| `title` | string | yes | As in the source (case title or order heading) |
| `forum` | string | yes | e.g. "National Consumer Disputes Redressal Commission" |
| `forum_type` | enum | yes | `consumer_commission` · `regulator_order` · `high_court` · `supreme_court` · `tribunal` (same as the contract filter) |
| `forum_id` | string | no | KG Forum node id when one exists |
| `date` | date | yes | Date of the order or judgment as printed on it |
| `citation` | string \| null | no | Neutral or reporter citation only if printed on the document; never constructed |
| `case_number` | string \| null | no | As printed |
| `parties` | {complainant[], respondent[]} | yes | As printed; individual consumers' names may be reduced to initials (privacy) |
| `outcome` | string | yes | Plain-English outcome, written from the operative part |
| `outcome_quote` | string | yes | Verbatim operative extract supporting `outcome` |
| `penalty` | string \| null | no | As stated in the order, e.g. "₹X penalty" (verbatim amount) |
| `statute_ids` | string[] | yes (may be empty) | KG Statute ids |
| `provision_ids` | string[] | no | KG Provision ids |
| `clause_types` | string[] | yes (≥1) | KG ClauseType ids the case concerns |
| `summary` | string | no | Short summary; `summary_author` required if present |
| `key_passages` | {text, char_start, char_end}[] | no | Verbatim spans of `text.txt` |
| `source_url` | url | yes | Official page or PDF |
| `retrieved_on` | date | yes | |
| `sha256` | hex64 | yes | Of `original.*` |
| `licence_note` | string | yes | Terms-of-use of the source site, e.g. "Government work; reproduced for research — see SOURCES_V2 §…" |
| `language` | string | yes | `en` (others out of scope for now) |
| `status` | enum | yes | `collected` · `verified` (a human checked meta against the original) · `withdrawn` |
| `appeal_note` | string \| null | no | Known appeal or later modification, with source; important for regulator orders |

Only `status: verified` cases are shown to users as real cases. `collected` cases are used
in evaluation only (CC-8).

---

## 1c. Retrieval (`/cases/search`)

**RAM budget assumed: 512 MB for the whole API process** (a typical free web-service tier).
If the human picks a larger free tier, the same design runs unchanged.

| Component | Choice | Memory |
|---|---|---|
| Lexical | BM25 (`rank_bm25` or a tiny custom Okapi BM25 implementation) over chunk tokens | < 20 MB for ~10k chunks |
| Dense | Small English sentence encoder exported to ONNX INT8, e.g. `BAAI/bge-small-en-v1.5` (384-d) or `sentence-transformers/all-MiniLM-L6-v2` (384-d). Pick on CC-8 relevance; check the licence on the model card (both currently list MIT / Apache-2.0 — confirm) | Model ~35–70 MB; chunk vectors precomputed offline (10k × 384 × float16 ≈ 7.5 MB) |
| Index build | Offline script `scripts/v2/build_case_index.py` → `artifacts/case_index/` (npy + json + MANIFEST with sha256) | — |
| Query time | Embed one query (~10–30 ms CPU), BM25 + cosine over all chunks (brute force, fine at this size) | — |

Existing load: LightGBM + featurizer ≈ 150–250 MB (measure in CC-2). If the dense model would
break the budget, fall back to BM25-only and report `components.case_dense: unavailable` in
health.

**Chunking.** Split `text.txt` on paragraph boundaries into chunks of about 120–220 words,
with 30-word overlap. Never split inside a quoted clause. Each chunk keeps `case_id`,
`char_start` and `char_end`, so the passage shown is an exact substring of `text.txt`.
Headers, footers and page numbers are stripped before chunking. The stripping is logged
(offsets map back to the original text).

**Finding → query.**
`query = clause_type.search_terms (from KG) + quote (first 300 chars) + names of the linked
provisions`. The clause type also acts as a filter: chunks from cases whose `clause_types`
include it get a +boost in fusion. Free-text queries (`query` field) skip the boost.

**Fusion.** Reciprocal Rank Fusion (k = 60) over BM25 top-50 and dense top-50, then group by
case and keep each case's best chunk. `relevance` in the response is the best chunk's
cosine similarity, mapped to [0, 1]. It is not the RRF score, because RRF is not
comparable across queries.

**Threshold and "no close match".** A case is returned only if
`cosine ≥ τ_dense` **or** its BM25 score is in the top decile for that query **and** the
case shares the clause type. τ is tuned once on the CC-8 relevance set (val split only) and
stored in `artifacts/case_index/MANIFEST.json`. If nothing passes, the response is
`results: []` with `note: "No close matches in our library for this clause."`. Results are
never padded.

**Verbatim.** `matched_passage` is `text.txt[char_start:char_end]`. A test asserts that it
is a substring for every result.

---

## 1d. Citation checker (`backend/app/v2/citations.py`, CC-5)

Runs on every LLM-produced text (chat, drafts, summary) and on guidance before it is
returned.

1. **Structured citations first.** Prompts require the model to cite only with markers that
   contain ids it was given: `[[clause:C12]]`, `[[statute:CPA-2019]]`,
   `[[provision:CPA-2019-S2-46]]`, `[[case:ncdrc-…]]`, `[[forum:district-commission]]`. The
   checker resolves every marker against the per-request allow-list: the clause ids in the
   document, plus the KG and case ids that were put in the prompt. A marker id outside the
   allow-list fails, even if it exists in the KG.
2. **Free-text legal references.** Regexes plus an alias table built from the KG
   (statute names and short names, "Section N", "s. N", "Article N", "v.", "vs", reporter
   patterns such as "(YYYY) N SCC N", "AIR YYYY", forum names, ₹ amounts and day counts near
   "within"). Every hit must match a KG alias or a case-library title or citation in the
   allow-list. Numbers (amounts, days) must appear verbatim in a cited node or passage.
3. **Quotes.** Any text in quotation marks attributed to the document or a case must be an
   exact substring, after whitespace normalisation, of the clause or the case `text.txt`.
4. **On failure:** (a) drop the failing sentence and retry generation once with the failure
   listed. (b) If it still fails, return the deterministic template answer (KG guidance /
   "I can't support that from our sources") with `grounded: false`. (c) Log the failure
   type and count only, not the user text. Never repair a citation by guessing.
5. **Output.** Markers become `citations[]` entries (`kind`, `ref_id`, `quote`,
   `source_url`). The answer text keeps readable names.

The contract's citation `kind` enum is `clause | statute | case`. Forum references are
checked the same way. A proposal to add `forum` is in CONTRACT_CHANGES.md.

---

## 1e. LLM provider layer (`backend/app/v2/llm/`, CC-6)

One interface, two providers chosen per request by `llm_mode`:

```python
class LLMProvider(Protocol):
    name: str                       # "api:<vendor>/<model>" or "local:<ollama-model>"
    def available(self) -> bool: ...
    def complete(self, system: str, messages: list[Msg], *, max_tokens: int, temperature: float,
                 json_schema: dict | None = None, timeout_s: float) -> Completion: ...
    def stream(self, ...) -> Iterator[str]: ...
```

- `local` wraps the existing Ollama client in `lexguard.py` (currently `qwen3:4b`). On a
  hosted deployment it is only available if the user runs Ollama and the browser can reach
  it. This needs a contract note, raised in CONTRACT_CHANGES.md.
- `api` reads the vendor, model and key from environment variables. The server never logs
  prompts. It sends only the clauses or passages needed, not the whole document, when
  possible.
- Both providers get the same prompts, the same temperature (0.2) and the same citation
  checker. `/config` lists only providers whose `available()` is true.

### Provider options (free or cheap tiers) — data use, from official pages, checked 2026-12-02

| Provider | Free / cheap tier | Prompts used for training? | Retention | Official sources | Fit for "no data retained" |
|---|---|---|---|---|---|
| Google **Gemini API** | Free tier (AI Studio key); paid tier | **Free ("Unpaid Services"): yes** — used to improve products, and human reviewers may read inputs and outputs. **Paid: no** | Paid: limited logging for abuse monitoring (confirm current period on the page); a ZDR doc page exists | [Gemini API Additional Terms](https://ai.google.dev/gemini-api/terms) (archived versions checked: [2025-05-20](https://ai.google.dev/gemini-api/terms-archive/terms_05_20_25), [2025-10-07](https://ai.google.dev/gemini-api/terms-archive/terms_10_07_25)); [Gemini ZDR](https://ai.google.dev/gemini-api/docs/zdr) | **Free tier: not acceptable.** Paid tier: acceptable after confirming the current terms |
| **Groq** (GroqCloud) | Free tier with rate limits; pay-as-you-go | Docs say customer data is not retained by default. Training commitment is in the Services Agreement / DPA (not read yet — **open item**) | Default: not retained for inference (doc text); **Zero Data Retention toggle** in Data Controls for all customers | [Your Data](https://console.groq.com/docs/your-data); [Privacy Policy](https://groq.com/privacy-policy) | Likely acceptable **with ZDR on**, once the DPA wording on training is read |
| **OpenRouter** (router to many vendors) | Free models and paid models | Depends on the downstream provider. Account settings let you opt out of providers that train, with separate switches for free and paid models | Prompt logging is opt-in at OpenRouter; ZDR routing is available per request or account | [Privacy & logging](https://openrouter.ai/docs/guides/privacy/logging), [Provider logging](https://openrouter.ai/docs/guides/privacy/provider-logging), [ZDR](https://openrouter.ai/docs/guides/features/zdr) | Acceptable only with ZDR routing enforced. Free models are often served by providers that may train or log — avoid for user documents |
| **Anthropic API** | No free tier (paid, cheap small models) | Commercial Terms: Anthropic may not train on Customer Content from the Services | Retention period is not stated in the terms page read; set by the DPA / privacy centre (**open item**); ZDR is available by agreement | [Commercial Terms](https://www.anthropic.com/legal/commercial-terms) | Acceptable for training; confirm the retention period |

**Recommendation (the human decides).** For staging and the review, use **Groq with Zero Data
Retention switched on** (free tier, fast open-weight models), after reading the DPA clause
on training. The fallback is the **Gemini API on the paid tier** (low cost, clear no-training
statement for paid use). Never use the Gemini or OpenRouter free tiers with user documents.
Keep `local` (Ollama) as "private mode". Whichever is chosen, the About page states the
vendor, the tier and the link to its data terms.

---

## 1f. Guidance generation (`/findings/guidance`, CC-4)

| Part of `Guidance` | Source | LLM role |
|---|---|---|
| `laws[]` (`LawRef`) | KG: ClauseType –MAY_ENGAGE→ Provision → Statute, filtered by edge `conditions` | None. `plain_english` comes from the Provision node |
| `possible_actions[]` (action, forum_id, forum_name, how_to_file, link, deadline, cost_note, steps) | KG: Provision –ENFORCED_IN→ Forum, Forum –CAN_ORDER→ Remedy, –SUBJECT_TO→ Deadline. `steps` are template lists stored on the Forum node | None |
| `if_signed` (immediate_steps, evidence_to_keep, can_be_avoided) | Templates per ClauseType, stored in `clause_types.yaml` and reviewed by a human. `can_be_avoided` must cite a Provision id | None (optional rephrase under the citation checker) |
| `negotiation_tips` | Templates per ClauseType | Optional rephrase |
| `related_case_ids` | Case library: `CONCERNS` edges ∩ retrieval top-k for the finding | None |
| Choice of forum level | Needs the claim value. It is not in `GuidanceRequest` today, so all three levels are shown with the rule "depends on the amount — see …". A contract proposal adds an optional `claim_value_inr` | None |
| `state` | Filters `conditions.state` edges (e.g. state rent laws); unknown → national-level guidance only | None |

Guidance is fully deterministic and works with no LLM. If an LLM rephrase is enabled, it
gets the deterministic JSON and may only reword strings. The checker then compares every id,
number and date with the original, and falls back to the template on any change.

---

## 1g. Risks and mitigations

| Risk | Mitigation |
|---|---|
| **Invented citations** (LLM adds a section, case or deadline) | Marker-only citations with a per-request allow-list; regex and alias scan of free text; verbatim quote check; retry once then template fallback; CC-8 red-team set measures the citation-validity rate (report in `reports/`) |
| **Wrong law in the KG** (a human or agent error in a node) | Provenance plus a verbatim `quote` on every node and legal edge; `verified` shown in the UI; nothing defaults to "checked"; a lawyer or faculty review list is generated from `verified: pending` |
| **Crossing into legal advice** | Wording is "may engage", "you could consider", "options include". `disclaimer` is on every response. No predictions of outcome. Chat refuses strategy for deceiving the other party (`refused_reason`). Draft outputs carry `[PLACEHOLDERS]` and a review notice |
| **Stale law** (amended rules, appeal reverses an order) | `Statute.status`; case `appeal_note`; `retrieved_on` shown; the KG CHANGELOG; a re-check list before the review |
| **Licence or terms problems with sources** | SOURCES_V2 records the terms per site; no scraping where terms forbid it; the human downloads manually where needed; originals over 5 MB stay out of git |
| **Latency** | Guidance and search are under 100 ms without an LLM. Chat is streamed (SSE). The API LLM uses a small fast model. Local mode warns that it is slower |
| **Cost** | The free or low-cost tier is chosen by the human. Prompts carry only the needed clauses and passages (≤ 4k tokens). Per-IP rate limit on `/chat` and `/draft`. Fallback to templates when the quota is exhausted |
| **Privacy** | Stateless server (contract). No prompt logging. Provider with ZDR or no training. Logs keep hashes and lengths only (AGENTS.md §5) |
| **Memory on a free host** | 512 MB budget; dense model optional with BM25-only fallback; index precomputed |
| **Thin library** (few relevant cases) | Honest "no close matches" note; target ≥ 40 verified cases before demoing similar-case search |

---

## Open items for CC-2 … CC-4 (short)
1. Read the Groq DPA (training) and Anthropic retention, and confirm current Gemini terms.
2. Confirm every lead in the §1a to-collect table from official texts before creating nodes.
3. Measure the API process RSS with the current model to confirm the 512 MB budget.
4. Contract proposals (CONTRACT_CHANGES.md): citation kind `forum`; optional
   `claim_value_inr`; `local` mode on a hosted deployment; neutral example titles.
