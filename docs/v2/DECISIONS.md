# LexGuard AI v2 — decisions log (owner: human)

| Date | Decision | Notes |
|---|---|---|
| 2026-12-02 | Document type first: `consumer_online` | Rental next |
| 2026-12-02 | Contract proposals 1–5 from CC-1 accepted → `api/openapi.yaml` 2.0.0-draft.2 | `forum` citation kind; `claim_value_inr`; `local` mode note; neutral example title; `deadline_provision_id` |
| 2026-12-02 | Hosted LLM: **Groq with Zero Data Retention ON**, provided its DPA says no training on customer data (CC-6 reads and quotes it). Fallback: Gemini API **paid** tier. Never free Gemini / free OpenRouter models with user documents | About page states vendor, tier, link to data terms |
| 2026-12-02 | Hosting: web on Vercel (free); API on a free Docker host — first choice Hugging Face Spaces (CPU), to be confirmed in AG-4. Keep the API lean anyway (design budget 512 MB; measure in CC-2) | Private mode = run the whole app locally (docker compose + Ollama) |
| 2026-12-02 | Company terms documents: kept for evaluation, git-ignored, not published on the hosted site. The demo uses text the user pastes or uploads | Avoids copyright question |
| 2026-12-02 | Verification: the human marks `checked_by_team` after comparing an entry with the official original; `checked_by_lawyer` only if a lawyer/faculty actually checks it | Nothing defaults to checked |
| 2026-12-02 | Knowledge-graph depth for the initial review (9 Dec): full guidance for 8 priority clause types — auto_renewal_trap, price_increase_on_renewal, data_selling, forced_arbitration, one_sided_arbitrator, class_action_waiver, no_refunds, unilateral_change. Others get a general consumer-guidance fallback until 14 Dec | |
| 2026-12-02 | Case-library targets: ≥ 20 collected by 6 Dec, ≥ 40 verified by 13 Dec | |
