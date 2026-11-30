# Tonight's plan: real Phases 1–3 before the review tomorrow

Goal for tomorrow: a **working, gated slice** of UnTrap with numbers that come from code.
- Real datasets
- LightGBM + TreeSHAP locally, and a transformer trained on Colab Pro
- Statute grounding and guardrails
- A clean demo page

Phases 4–7 (OCR, agents, extension, release) are presented as the roadmap, with their
gates already defined.

| Time (IST) | What | Who |
|---|---|---|
| now–22:30 | **Phase 1** data (running). Then you audit 50 rows (~30 min) | Agent + you |
| 22:30 | Upload `data/processed` zip to Drive; Phase 2 notebook can start training on Colab | You |
| 22:30–01:00 | **Phase 1b** hard test sets: 600+ challenge items + real-world probe from public Indian terms | Agent |
| 00:00–01:00 | You verify every probe label in `data/audit/probe_audit.csv`, read 5 items per category, then tag `testsets-frozen` | You |
| 01:00–03:00 | **Phase 2** Track A locally; Colab Track B results come in; `eval_challenge.py` runs once on the final scorer | Agent + Colab |
| Morning | Update proposal numbers; rehearse the demo | You |

Phase 3 (statute RAG, guardrails, demo page) moves to the roadmap for tomorrow unless the
night goes much faster than planned.

Colab training only uses train/val, so it can run **in parallel** with Phase 1b. The test
sets just have to be frozen before anything is scored on them.

**Stop rule.** If Phase 2 isn't green by 03:00, stop and sleep. Present Phase 1 and the
hard test sets with their real reports, and Phase 2 as in progress. A rested demo of real work beats a
broken all-nighter.

---

## Prompts (paste each into a NEW Antigravity conversation)

### Phase 1
```
/phase-1-data

Continue building UnTrap. Before doing anything:
1. Read AGENTS.md, docs/PROPOSAL.md and .agents/skills/phase-1-data/SKILL.md in full.
2. Run `python gates/gate.py --phase 0` with the .venv Python. If it is not PASS, stop and tell me.
3. Produce an Implementation Plan for Phase 1 only and wait for my approval. For each
   corpus give the exact source, version, licence and the label mapping rules. If a download
   needs a licence click or login, stop and ask me.
Do not edit anything inside gates/. When you finish, run `python gates/gate.py --phase 1`
and show me the result table in your Walkthrough.
```

### Phase 1b (hard test sets, new conversation, after Phase 1 passes)
```
/phase-1b-testsets

Continue building UnTrap. Before doing anything:
1. Read AGENTS.md, docs/PROPOSAL.md and .agents/skills/phase-1b-testsets/SKILL.md in full.
   Do NOT open data/custom/ or reuse any Phase 1 template families or sentence frames.
2. Run `python gates/gate.py --phase 1`. If it is not PASS or PASS_WITH_WARNINGS, stop.
3. Produce an Implementation Plan for Phase 1b and wait for my approval. List the challenge
   categories with target counts, and the 20+ public Indian sources (by category and URL)
   you will open for the real-world probe. No logins, no scraping tools.
Write docs/ANNOTATION_GUIDE.md first. Do not edit anything inside gates/. When you finish,
run `python gates/gate.py --phase 1b` and tell me exactly what I need to audit and sign.
```

### Phase 2 (the Colab notebook comes first, so training runs in parallel)
```
/phase-2-model

Continue building UnTrap. Before doing anything:
1. Read AGENTS.md (especially §8 Colab and §9 LLM policy), docs/PROPOSAL.md and
   .agents/skills/phase-2-model/SKILL.md in full.
2. Run `python gates/gate.py --phase 1b` and check that the git tag testsets-frozen exists.
   If they do not pass yet, you may ONLY write notebooks/02_train_transformer.ipynb (it
   reads train/val only), then stop and wait. Never open data/challenge/ or data/probe/
   except in scripts/eval/eval_challenge.py.
3. Produce an Implementation Plan for Phase 2 and wait for my approval.
Order of work: FIRST write notebooks/02_train_transformer.ipynb so I can start training
on Colab Pro (A100) right away, with clear cells for: mounting Drive, loading the data
zip, verifying MANIFEST SHA-256s, the model/lr sweep, val-only selection, ONNX INT8 export,
and the run card. THEN build Track A (LightGBM + TreeSHAP) locally. Finally, once I put
the export in artifacts/transformer/, build the ensemble and eval_transformer.py.
Do not edit anything inside gates/. Run `python gates/gate.py --phase 2` at the end.
```

### Phase 3
```
/phase-3-legal-rag

Continue building UnTrap. Before doing anything:
1. Read AGENTS.md (especially §6 legal accuracy and §10 design standard),
   docs/PROPOSAL.md and .agents/skills/phase-3-legal-rag/SKILL.md in full.
2. Run `python gates/gate.py --phase 2`. If it is not PASS or PASS_WITH_WARNINGS, stop.
3. Produce an Implementation Plan for Phase 3 and wait for my approval.
Write the statute YAMLs FIRST, with official source_url values and verified_by "PENDING",
so I can verify them against the official sites while you build the RAG, guardrails, API
and demo page. Never invent section numbers; mark unknowns "TO-VERIFY".
Do not edit anything inside gates/. Run `python gates/gate.py --phase 3` at the end and
include screenshots of the demo page (all 4 samples) in the Walkthrough.
```

---

## On Colab (Phase 2)

1. In Colab, choose **Runtime → Change runtime type → A100** (or L4).
2. Upload `data/processed` (zip + `MANIFEST.json`) to a Drive folder such as
   `MyDrive/untrap/`.
3. Open `notebooks/02_train_transformer.ipynb` from your repo (File → Upload notebook)
   and run it top to bottom. The checksum cell must pass. If it fails, the data on Drive
   doesn't match your repo.
4. Download the exported folder (`model.onnx`, tokenizer files, `MANIFEST.json`,
   `run_card.json`) into `C:\Untrap-main\artifacts\transformer\`. Copy `run_card.json`
   into `notebooks/` too.
5. Tell the agent: "The transformer export is in artifacts/transformer/. Continue Phase 2."

---

## Before the review: make the proposal honest and strong

Edit `docs/PROPOSAL.md` (or the copy you present):

1. **§5–6 numbers.** Replace every metric and latency with the values in
   `reports/eval_model.json`, `reports/latency.json`, `reports/shap_check.json`,
   `reports/eval_transformer.json`, `reports/rag_eval.json` and
   `reports/guardrail_eval.json`. If a target wasn't met, say so and show the target next
   to the result. Faculty respect that.
2. **Data table (§5.1).** Use the counts in `reports/data_report.json`, and add the new
   corpora (CLAUDETTE, ToS;DR, CUAD) if they were used.
3. **§4 status tags.** Phases 1–3 become `[IMPLEMENTED · gate PASS]` only if their gate
   passed. Sprints 1–3 stay `[PLANNED]`.
4. **§4.2 example.** Change `RBI-EMANDATE-2019-2022` to `RBI-EMANDATE-2026`, and set
   `requires_confirmation` to `true` for `ARM_KILLSWITCH`.
5. **Absolute words.** Change "guarantee 100%" and "zero-hallucination" into measured
   statements, e.g. "0 cross-category leaks across N test queries".
6. **Add a short "Engineering process" slide or section.** Cover the phase gates
   (`gates/PROGRESS.md`), the locked thresholds, the freshness check on reports, and the
   human sign-offs. This is your strongest answer to "how do we know these numbers are real?"

## Demo order tomorrow (≈6 minutes)

1. `gates/PROGRESS.md`: show the gated build process (30 s).
2. The demo page, with these samples:
   - multi-trap contract → Grade F, SHAP highlights, statute chips (90 s)
   - negated safe contract → Grade A (45 s)
   - prompt injection → REFUSED at Stage 1; then off-topic text → REFUSED at Stage 2 (45 s)
3. `reports/eval_transformer.json` and `reports/eval_challenge.json`: LightGBM vs
   transformer vs ensemble, on the random test split, the 600+ item challenge suite
   (per category) and the real-world probe. Show where it fails, not just where it wins (90 s).
4. The roadmap for Phases 4–7, using their gates as the definition of done (60 s).
