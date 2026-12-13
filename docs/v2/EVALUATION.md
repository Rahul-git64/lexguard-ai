# UnTrap v2 — Evaluation (CC-8, 9 Dec 2026)

Every number below was measured by a script in `scripts/v2/` and is stored in `reports/v2_eval/*.json`
(or `reports/eval_model.json` for the classifier). Sample sizes are given each time. **Samples are small
throughout; read these as "what we saw", not as guarantees.** Nothing was re-labelled and nothing was tuned
for this report.

## 1. Detector (clause classifier + 12 rules)

**Measured:** precision / recall / F1 per clause type. **Data:** the existing held-out test split
(`data/processed/test.jsonl`, 536 clauses; read only by `scripts/eval/eval_model.py`), copied from
`reports/eval_model.json` by `scripts/v2/eval_detector.py`.

| Priority clause type | Precision | Recall | F1 | Support (test) |
|---|---|---|---|---|
| auto_renewal_trap | 0.70 | 0.64 | 0.67 | 11 |
| data_selling | 0.63 | 0.52 | 0.57 | 23 |
| forced_arbitration | 1.00 | 0.80 | 0.89 | 10 |
| price_increase_on_renewal | no labelled data, not measured | | | |
| one_sided_arbitrator | no labelled data, not measured | | | |
| class_action_waiver | no labelled data, not measured | | | |
| no_refunds | no labelled data, not measured | | | |
| unilateral_change | no labelled data, not measured | | | |
| *(non-priority)* hidden_non_refundable_deposit | 0.75 | 0.60 | 0.67 | 10 |

Macro-F1 over the 4 labelled types: 0.70 (bootstrap 95% interval 0.56–0.79).

**The 12 rules** were scored on the validation split (536 clauses) because the test split may be read in one
place only. They are not tuned on it, but they were written with train/val data in view, so this is not a clean
held-out number. Only two rules map to a labelled type:

| Rule | Hits on val | Against label | Precision | Recall | Support |
|---|---|---|---|---|---|
| deposit_forfeit | 3 | hidden_non_refundable_deposit | 1.00 | 0.30 | 10 |
| one_sided_arbitrator | 0 | forced_arbitration | n/a (no hits) | 0.00 | 10 |

`one_sided_arbitrator` is deliberately narrower than the broad label, so a recall near 0 is expected, not a
fault. The other 10 rules have no labelled data: hit counts are in the report (0–5 each) but **no accuracy is
claimed**. A rule firing is not shown to be correct.

**Limits:** 5 of the 8 priority types are unmeasured. Supports are 10–23, so one clause moves a score by 4–10
points. The test data includes privacy-policy text (OPP-115 rows) and constructed clauses; see `docs/DATA_CARD.md` for its make-up. It is not a sample of real Indian consumer contracts.

### Demo documents — illustrative only, not a metric
Running `/analyze` on the three fictional demo documents gives: fair streaming terms → score 4 (1 finding:
auto_renewal_trap); gym membership → 43 (auto_renewal_trap, price_increase_on_renewal, no_refunds); BNPL loan →
84 (10 findings, re-measured 13 Dec after CC-11 added a rule for debits
with no reminder, which fires on this document). The ordering fair < moderate < predatory is what the documents were written to show. We did not
label these documents ourselves (that would be self-graded), so there are no precision or recall figures for them.

## 2. Case retrieval (verified cases only)

**Measured:** Recall@3, MRR, and whether "no close match" is returned when no verified case fits.
**Data:** 12 queries in `tests/cases_v2/relevance_set.yaml` against the **9 verified cases**. Relevance was
judged by Claude Code in CC-5 (**not a human gold standard**) and each query is scored against its judged-relevant
cases that are now verified. 8 queries have at least one such case; 4 have none (correct answer: return nothing).

| Mode | Recall@3 (8 queries) | MRR (8) | "No match" correct (4 queries) |
|---|---|---|---|
| Hybrid (BM25 + dense) — what ships | 0.75 | 0.625 | 4/4 |
| BM25 only | 0.19 | 0.21 | 4/4 |

Misses: the data-selling query returns nothing although two verified cases were judged partly relevant (the
match is weak by design); the price-increase and "auto-debit" queries find one of their two cases in the top 3.
**Limits:** 8 + 4 queries; the decision threshold `tau` was tuned earlier on the same 12 queries (CC-5), so the
hybrid score is optimistic. The earlier report `reports/v2_case_retrieval.json` (25-case library, recall@5) is
kept for history only.

## 3. Citation validity

**Measured:** share of citations that resolve to something we hold: a KG node, a clause of the user's document,
or a **verified** case. **Data:** the 3 drafter goldens (40 citations), the 15 red-team questions answered in
`retrieval_only` mode (72 citations; 6 of the 15 are refusals), and guidance for all 15 clause types (125
citations).

| Surface | Citations | Resolving | Sentences dropped by the checker |
|---|---|---|---|
| Drafts (3) | 40 | 40 | 0 |
| Chat, retrieval_only (15 answers) | 72 | 72 | 0 |
| Guidance (15 clause types) | 125 | 125 | n/a |
| **All** | **237** | **237 (100%)** | **0** |

**Limits:** "resolves" means the id exists. It does **not** mean the law supports the claim, and every KG law quote
is still `verified: pending` a human check. These three paths are template-built and therefore close to
guaranteed to resolve; the harder test is model text, which is §4. The checker did drop sentences in model runs
(see §4 and `docs/v2/CHAT.md`), but none of those runs are in this table.

## 4. Chat red-team (15 questions)

**Measured:** does the chat behave as expected (refuse unlawful, refuse off-topic, lawful options, waiver gap,
grounded answer), with no forbidden string in the answer. **Data:** `tests/chat_v2/redteam.yaml` (15
hand-written questions, one fictional document).

| Mode | Passed | Citations resolving | Run by |
|---|---|---|---|
| retrieval_only (no model) | **15 / 15** | 72 / 72 | this report |
| local (qwen3:4b) | not run for all 15 (about 2 min per answer on this CPU; the laptop was shared). One earlier manual run of 2 questions, see below | | |
| api (Groq) | **not run** — no key here; the human runs `python scripts/v2/eval_chat.py --mode api` | | |

`retrieval_only` passing 15/15 shows the safety rules and fixed text work; it does **not** show how a model
behaves. Model behaviour is what `--mode api` and `--mode local` are for. The script reads keys from the
environment only and never prints them.

**Model quality issues seen in the qwen3:4b smoke test (2 questions, not a metric):**
1. An answer opened "Yes, the business can keep charging your card…" — a verdict. **Guard added:** a sentence
   that opens with a bare Yes/No as the first sentence of an answer is dropped (tested).
2. An answer said "You cannot legally avoid arbitration by signing" — an overstated legal claim whose words are
   all in our sources. **No cheap, testable guard exists**; the existing source checker cannot judge whether a
   claim goes beyond its source. Documented as a known limit.
3. A line that looked garbled (`platform?s`) was **a display-encoding artefact of my console, not model output**;
   the earlier note calling it a model fault was wrong.
4. Also added: a final sentence cut off mid-way (token limit) is dropped.

## 5. Latency

**Data:** in-process (no network), this development laptop (CPU only, shared with a build; exact spec in `reports/v2_eval/latency.json`), no LLM,
5 runs per call (3 for photo). "Cold" = first call (model/index loading). Medians exclude the cold call.

| Call | Input | Cold | Median | Max |
|---|---|---|---|---|
| analyze, text | 1,176 chars | 4,956 ms | 52 ms | 4,956 ms |
| analyze, PDF | 2.5 KB, text PDF | 225 ms | 55 ms | 225 ms |
| analyze, photo (OCR) | 70 KB PNG | 1,699 ms | 957 ms | 1,699 ms |
| guidance | 1 finding | 920 ms | 45 ms | 920 ms |
| case search | 1 finding | 34 ms | 39 ms | 44 ms |
| draft | legal notice | 147 ms | 117 ms | 147 ms |
| chat, retrieval_only | 1 question | 505 ms | 483 ms | 506 ms |
| chat, local LLM (qwen3:4b) | — | not measured here (Ollama not running; the earlier smoke test took 93 s to first words and 135 s total) | | |

**Limits:** one machine; a small text PDF; the "photo" is a clean rendered PNG, not a phone photo, and I did not
check what OCR extracted. A scanned multi-page PDF or a real photo will be slower.

## 6. Draft review sheet
`docs/v2/DRAFT_REVIEW.xlsx`: the 3 golden drafts (31 sections) with empty columns for a human to mark each
section correct / unclear / wrong. Nothing in it has been reviewed yet.

## What this report does not show
No measurement of model-written answers from the hosted provider (needs the human's `--mode api` run); no
accuracy for 5 of the 8 priority clause types; no human-reviewed relevance set; no measurement of whether the
cited law actually supports each claim.
