# STATUS — Claude Code

## Task CC-1 — v2 design (2026-12-02) · status: review

**Built (documents and schemas only; no endpoint or feature code)**
- `docs/v2/DESIGN.md` covers:
  - (a) Knowledge graph: 7 node types plus Case, 11 edge types, provenance fields, and
    versioned YAML in `legal/kg/v1/`. It maps the 4 model labels and 12 rules in
    `lexguard.py` to 15 clause types, with a per-type to-collect list of statutes and forums.
  - (b) Case-library layout and `meta.json` fields.
  - (c) Retrieval: BM25 + small ONNX embedder, RRF (k=60), a val-tuned threshold, verbatim
    passages and "no close match" behaviour, on an assumed **512 MB** RAM budget.
  - (d) Citation checker: marker ids with a per-request allow-list, alias scan, quote check,
    retry once, then template fallback.
  - (e) LLM provider interface and a table of 4 vendors with official-terms links.
  - (f) Guidance comes only from the KG; the LLM may optionally rephrase.
  - (g) Risks and mitigations.
- `docs/v2/SOURCES_V2.md`: 17 Indian consumer-online services (the human saves the pages),
  7 case and order sources (target ≥ 40 verified), and 13 statute instruments from official
  sites. Each has terms and robots notes and an "obtain" method.
- `legal/kg/schema.json` and `data/cases/schema.json` (JSON Schema 2020-12).
- 5 proposals appended to `docs/v2/CONTRACT_CHANGES.md`. TASKS row CC-1 set to `review`.

**Files changed:** the 4 files above, plus `docs/v2/CONTRACT_CHANGES.md`,
`docs/v2/TASKS.md` and this file. Branch `v2/backend`, cut from master `dffa144`.

**How to check**
`python -c "import json,jsonschema; [jsonschema.Draft202012Validator.check_schema(json.load(open(p))) for p in ('legal/kg/schema.json','data/cases/schema.json')]"`

**Tests:** no Python code changed, so there were no area tests to run. Schema check: both
schemas pass the 2020-12 metaschema. Sample KG and case instances validate. Missing
provenance on a `MAY_ENGAGE` edge is rejected. `status: verified` with
`verified_by: PENDING` is rejected.

**Honesty notes**
- No legal fact is asserted. Every section number, forum, deadline and case in DESIGN §1a
  and SOURCES_V2 is labelled a lead or "confirm", for CC-3/CC-4 to verify from official text.
- Specific orders (CCPA–PhysicsWallah / McAfee, CCI–Google Play, the NCLAT appeal) come from
  news and law-blog reports, not official copies. Reports even disagree on the NCLAT figure.
- The provider data-use table cites official pages. For Gemini, only archived term versions
  were readable in search, so the current page must be re-checked. The Groq DPA (training)
  and the Anthropic API retention period were not read: these are **open items**.

**Open problems**
- Grahak-Nyay licence unknown, and its data is Q&A, not judgments.
- The 512 MB budget is assumed; measure the RSS in CC-2.
- The rule `content_license` may have no clear consumer remedy (it may become an
  "informational only" clause type).
- The contract example title "In re: PharmEasy auto-renewal (CCPA)" is unverified; a
  replacement is proposed.

**What the human must do / decide**
1. Choose the API LLM vendor and tier (recommendation: Groq with ZDR on; fallback Gemini
   paid tier). Never use a free tier that trains on prompts.
2. Choose the hosting tier, which sets the RAM budget (512 MB assumed).
3. Accept or reject the 5 contract proposals and edit `api/openapi.yaml` yourself.
4. Decide whether excerpts of company terms may be shown in the deployed demo (copyright).
5. Manually download the terms pages and any portal-only judgments listed in SOURCES_V2
   (e-Jagriti / CONFONET searches).
6. Name who will set `verified_by` on KG nodes and cases (team / lawyer / faculty).
7. Merge `v2/backend` into master when satisfied.
