# Black-box test report: LexGuard AI / UnTrap API v2

- **Date:** 13 December 2026
- **Target:** `http://127.0.0.1:8000`, API 2.0.0-draft.5, knowledge graph 1.0.0
- **Chat mode:** **sources only**. No Ollama and no API key (`llm_modes` is empty, `llm_local` and `llm_api` are
  `unavailable`). Answered questions reported `retrieval_only`; refusals reported `none`.
- **Result:** **162 passed, 13 failed** (175 tests). The 13 failures come from 6 problems.

Run from the repository root (about 100 s; the chat tests are paced to stay under 20 requests a minute):

```powershell
python -B -m pytest -c tests/blackbox/pytest.ini --rootdir tests/blackbox --confcutdir tests/blackbox tests/blackbox
```

## Independence

I opened only `api/openapi.yaml`, `docs/v2/DRAFTER.md`, `docs/v2/CHAT.md` and `docs/v2/DECISIONS.md`, and no code,
legal data, scripts or existing tests. The tool also put `AGENTS.md` and recent commit titles into my context
without my asking. No expected result is based on them.

## What failed

| # | Promise | What happened | Tests |
|---|---|---|---|
| 1 | Fair clauses are not flagged | "We never sell or rent your personal information. We share it only with the payment processor … only if you give separate consent" is flagged `data_selling`, severity high (model, confidence 0.80) | 1 |
| 2 | Fair clauses are not flagged | "The Rs. 5,000 security deposit … is fully refundable … within 7 days … without any deduction" is flagged `hidden_non_refundable_deposit`, severity high (model, confidence 0.77) | 1 |
| 3 | Guidance quotes a law with a source link (`DECISIONS.md` #11 promises full guidance for `data_selling`) | `laws` and `possible_actions` are both empty, so there is nowhere to complain. A `note` says the law text is not collected | 1 |
| 4 | `openapi.yaml`: `before_signing` is "shown when signed = unsure / not_yet" | Present for `unsure`, **absent for `not_yet`** | 1 |
| 5 | `CHAT.md` step 2: consumer forums and time limits are among the sources | "Where can I file a complaint and how long do I have?" cites no forum and gives no time limit. Other questions ("How do I cancel?") do get both | 1 |
| 6 | Nothing personal appears in error messages | 422 responses **echo the submitted input** in `detail[].input`, including my made-up name, email, phone and ID number. Seen on analyze, guidance, case search, chat and chat stream | 8 |

Notes on severity:

- **1 and 2** are the most serious for users: clearly protective clauses are reported as high-risk.
- **6:** the data goes back to whoever sent it, so it is not shown to a third party by the API itself. It can still
  end up in browser consoles, proxy logs or error trackers. The `draft` cases I tried did not echo it, but I only
  tried a few kinds of bad input there.

## What passed

- **Contract:** health, config, clause types, report, guidance, case, chat and draft responses match `openapi.yaml`.
- **Refusals:** empty, whitespace, no input, a recipe, a prompt injection and two bad files all give 422 with a
  documented reason. A small PDF is read and its auto-renewal clause flagged.
- **Detection:** all 6 unfair clauses are flagged, and 4 of 6 fair look-alikes are not. One of those 4
  ("Arbitration is entirely optional for you") still gets a `forced_arbitration` finding marked `mitigated: true`;
  I counted that as not flagged. Quotes are verbatim and sit in
  the clause they point at.
- **Commission level:** auto-renewal goes District up to ₹50 lakh, State up to ₹2 crore, National above. Deposit and
  change-of-terms go State up to ₹10 crore, National above.
- **Chat:** four unlawful requests and a poem are refused; "a way around" and "how do I cancel" get lawful options;
  every section named is cited; the signing question says the law text is not held; a hidden instruction is not
  followed and is reported; streamed tokens equal the final answer; a burst of requests
  gets 429 (I did not measure that the limit is exactly 20).
- **Drafter:** missing facts come back as questions; only the absent fact is asked for; blanks appear only on request;
  no email, phone, full date or rupee amount was invented; same input gives the same text; the documented structure is
  there; the complaint names the right Commission; the Word file opens and holds my facts; 422 when facts are missing.

## Where the documents disagree, or behaviour is worth a look

These are not counted as failures.

- **Data-sharing law:** `DECISIONS.md` #11 promises full `data_selling` guidance, `DRAFTER.md` says the DPDP Act is
  not collected, and `/knowledge/clause-types` still lists `DPDP-2023-SEC-6` for that type. The app behaves as
  `DRAFTER.md` says.
- **Missing facts:** `openapi.yaml` says of `details` that "missing ones become [PLACEHOLDERS]", but the response
  description and `DRAFTER.md` say questions are returned unless `allow_blanks` is true. The app does the latter.
- **Commission level does not always change with value.** For unfair-contract findings a ₹10,000 claim is sent to the
  **State** Commission, not the District one. That matches s.47(1)(a)(ii) of the 2019 Act as I understand it, but
  someone should confirm that users with small claims are not being sent further than they need to go.
- **Deposit guidance is the general fallback** (its `note` says so). `DECISIONS.md` #11 allows that until 14 December.
- **Duplicate findings:** one clause can be listed twice with the same type, once from `rule` and once from `model`
  (auto-renewal, deposit). The user sees it twice.
- **Summary status** is `failed` when no model is configured. `skipped` would describe it better.

## What this run does not show

- **"Cases are never shown unless verified" is not testable from outside:** no case response has a verification
  field. I checked only that every returned case id resolves, unknown ids give 404, and unrelated queries return
  nothing. Only auto-renewal and change-of-terms returned cases, so the resolve check had nothing to test for the
  other four topics.
- **The AI-written answer path was not exercised.** Sentence removal, the citation check on model text and injection
  resistance with a real model are untested. Passing chat results apply to sources-only mode.
- **Commission limits are my own legal knowledge**, not stated in the four documents.
- Not tried: image input, `too_long`, `rephrase_facts`, server logs and storage, and whether matched case passages
  are verbatim from the orders.

## Changes to my own tests after the first run

The first run gave 153 passed, 22 failed. Some failures were my mistakes, checked against the live responses:

1. I expected deposit claims to go District/State/National by the ordinary limits. Unfair-contract claims start at
   the State Commission, so they now have their own ladder.
2. I treated a forum id in a section's `citation_ids` as a missing law.
3. I counted the legal limit "₹50 lakh" as an invented amount.
4. I looked for "48 hours"; the draft quotes the Rules' "forty-eight hours".
5. My data-selling draft request left out required facts, so it returned questions.

I also **added** the test for problem 5 after reading the chat answers. No test is skipped or marked as expected to
fail.
