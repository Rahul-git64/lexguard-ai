# LexGuard AI drafter: how it works

The drafter turns a finding ("this term may be unfair") into a letter or complaint a consumer can send.
It does **not** write free text. Every legal sentence comes from an official text we hold, word for word.

## The method, in four steps

1. **Requirements spec.** Each document type has a spec in `legal/drafter/v1/<type>.yaml`. It lists:
   - the facts it needs, each with a plain-English question;
   - the sections, in order;
   - which kinds of law each section may cite.
2. **Fact form.** The user's details fill the facts. Nothing is invented: no names, dates, amounts,
   addresses or events. If a required fact is missing, the drafter returns the questions
   (`missing_fields`) instead of a draft. Only if the user asks for blanks does it insert visible
   `[PLACEHOLDERS]` to fill by hand.
3. **Template plus knowledge-graph citations.** Each section is built from a fixed template. Legal
   sentences quote a provision from the knowledge graph exactly and carry its id.
   - **Which Commission:** chosen by the same function the guidance page uses, from the value limits in
     the Jurisdiction Rules 2021 and the Consumer Protection Act 2019.
   - **Time limits:** taken from the quoted provisions (two years to file; 48 hours and one month for
     grievance officers).
4. **Citation check.** Every section goes through the citation checker:
   - Each law, forum, quote, amount and time period must be found in the sources allowed for that draft.
   - Any sentence that fails is removed and counted, and the user sees a warning.
   - Logs keep only counts, never personal details.

The same input always gives the same draft. A Word file of the same draft is available from
`/api/v2/draft/docx`.

## Standard structure

Every document follows a fixed pattern. Paragraphs in the body are numbered continuously.

**Consumer complaint**

| # | Part | What is in it |
|---|---|---|
| 1 | Cause title | "BEFORE THE <Commission>, <place>", "Consumer Complaint No. ____ of 20__", Complainant, Versus, Opposite Party |
| 2 | Title of the complaint | "Complaint under Section 35(1)(a) of the Consumer Protection Act, 2019" (a cited law reference) |
| 3 | Numbered body | Facts, the term, grounds, jurisdiction, limitation |
| 4 | Prayer | "It is therefore most respectfully prayed …" with lettered reliefs from what you asked for |
| 5 | List of documents | Annexure A-1, A-2 … from your documents |
| 6 | Signature | Complainant, date |
| 7 | Verification | "I, <name>, … verify that paragraphs 1 to N are true to my knowledge", place and date, signature |
| 8 | Filing note | For you only; remove before filing |

**Legal notice**

| # | Part |
|---|---|
| 1 | "LEGAL NOTICE", "By Registered Post / Email", date |
| 2 | To (the company) and From (you) |
| 3 | Subject, "Sir/Madam", "I, the undersigned …" |
| 4 | Numbered body: facts, the term, legal position, demand, time to comply, what happens otherwise |
| 5 | "Without prejudice …", signature, "Copy retained by the sender" |

You send the notice yourself, so it says "I, the undersigned", not an advocate's "Under instructions from".

**Complaint to the grievance officer**

| # | Part |
|---|---|
| 1 | To (Grievance Officer), From (you, with order id), date |
| 2 | Subject with order or account number, "Sir/Madam" |
| 3 | Numbered body: what happened, the term, why it concerns you, request, the 48-hour and one-month duty (quoted) |
| 4 | "Without prejudice …", signature |

**Fixed wording and the checker.** The prayer, verification and signature wording is fixed template text. It names
no law, and it goes through the same citation checker as everything else (there is no bypass). Every legal reference,
including the Section 35 line, is marked with its knowledge-graph id.

**Word export:** court heading centred, bold headings, numbered paragraphs as text, signature blocks on the right.

**Not the official form.** This follows the usual layout of an Indian complaint and notice. It is not the official
e-Daakhil / e-Jagriti form, and the official verification or affidavit format is not in the texts we hold (KG_GAPS G8).

## What it will not do

- **State law it has not read.** For example, data-sharing law (the DPDP Act) is not collected yet, so a
  data-selling draft says so instead.
- **Say that signing does not waive your rights.** No law text we hold supports that sentence yet, so it
  is left out with a warning (KG_GAPS G12).
- **Copy the official e-Daakhil form or affidavit format.** We don't hold them yet (KG_GAPS G8).
- **Treat unchecked law as settled.** Law not yet checked by a person is listed as "pending check".
- **Give legal advice.** Every draft says: *Not legal advice — review before sending.*

## How to add a document type

1. Write `legal/drafter/v1/<type>.yaml`: fields (required and optional, each with a question and a
   placeholder), and sections (each with a `builder` and the node types it `may_cite`).
2. Add any new builder function to `backend/app/v2/drafter.py`. Builders may only quote knowledge-graph
   nodes and mark them `[[provision:ID]]` or `[[forum:ID]]`. A section that cites a node type its spec
   does not allow is an error.
3. If the law it needs is not in the graph, add it first (`docs/v2/KG_HOWTO_ADD.md`).
4. Add golden, missing-fields, grounding and determinism tests in `tests/drafter_v2/`.

## Later (CC-6)

One hook, `rewrite_facts`, may let a language model rephrase **only the user's facts paragraph**. The
law sections are never rewritten.
