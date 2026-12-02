# How to run the v2 prompts (for the human)

1. Open the prompt file from `docs/v2/prompts/` and check its MODEL CHECK block.
2. Select that model and thinking level in the tool **before** pasting.
3. Paste the whole file. The agent replies with one MODEL CHECK line and stops.
4. Look at the model picker. If it matches, reply `yes`. If not, switch and paste again.
5. When the agent finishes, it says "please relay STATUS_... to Claude": paste that file to Claude.
   Claude reviews it and gives you the next prompt.

Order for 3 Dec (the two tools can run at the same time):
- Claude Code: CC-1 (Opus 5.5, High) → after Claude reviews it → CC-2 (Sonnet 5.5, Medium)
- Antigravity: AG-1 (Orchestrator (Neon)) — approve its Implementation Plan when it asks.

Never paste a prompt with a different model "just this once" — that's what burns quota.
