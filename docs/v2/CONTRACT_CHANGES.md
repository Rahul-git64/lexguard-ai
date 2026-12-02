# Contract change proposals

| Date | From | Change | Why | Status |
|---|---|---|---|---|
| 2026-12-02 | Claude Code (CC-1) | `ChatResponse.citations[].kind`: add `forum` to `[clause, statute, case]` | Contract says every forum reference must come from the KG; chat answers name forums ("District Commission") and the checker needs a kind to attach the id + source_url | accepted |
| 2026-12-02 | Claude Code (CC-1) | `GuidanceRequest`: add optional `claim_value_inr: number` | Which Consumer Commission level applies depends on the claim value; without it guidance must list all levels with "depends on amount" | accepted |
| 2026-12-02 | Claude Code (CC-1) | `LlmMode.local` description: state that on a hosted deployment `local` works only when the server can reach an Ollama instance; `/config.llm_modes` lists only available modes | Avoids the web app offering "private mode" that cannot work on the hosted server | accepted |
| 2026-12-02 | Claude Code (CC-1) | `CaseSummary.title` example `"In re: PharmEasy auto-renewal (CCPA)"` → a clearly fictional placeholder (e.g. `"<Case title as printed on the order>"`) | Honesty rule 4.2: an example that reads like a real case can leak into stub data shown in the UI; we have not verified such a case exists | accepted |
| 2026-12-02 | Claude Code (CC-1) | `Guidance.possible_actions[].deadline` example cites "CPA 2019, s.69": keep only once CC-4 verifies it; consider adding `deadline_provision_id` so the checker can verify deadlines structurally | Deadlines are legal facts and must be traceable to a KG Provision | accepted |
