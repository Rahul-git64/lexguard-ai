# Start here: building UnTrap from an empty `Untrap-main` folder

Do steps 1–4 once yourself (about 15 minutes). After that, the agent does the building
and you review each phase.

## Step 1 — Install the tools (only what Phase 0 needs)

| Tool | Version | Check it works |
|---|---|---|
| Python | 3.11 or 3.12 | `python --version` (macOS/Linux: `python3 --version`) |
| Git | any recent | `git --version` |
| Antigravity | latest | opens and you are signed in |

You'll need these later. The agent will remind you when:
- **Node.js 20+** for Phase 6 (the extension and web UI)
- **Tesseract OCR** for Phase 4 (on Windows, use the UB-Mannheim installer and tick "Add to PATH")

On Windows, tick **"Add python.exe to PATH"** in the Python installer.

## Step 2 — Put the kit into the folder

Unzip `untrap-antigravity-kit.zip` **directly into** `Untrap-main`, so the result looks
like this, with no extra folder level in between:

```
Untrap-main/
├── .agents/skills/...      ← if you can't see it, turn on "show hidden files"
├── AGENTS.md
├── START-HERE.md
├── README-KIT.md
├── docs/PROPOSAL.md        ← your proposal, already in place
└── gates/...
```

## Step 3 — Create the environment and lock the quality bar

Open a terminal **inside `Untrap-main`**. In Antigravity, use Terminal → New Terminal.

**Windows (PowerShell)**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install pyyaml ruff pytest
python gates/gate.py --list
python gates/gate.py --lock
git init
git add .
git commit -m "kit: rules, phase skills, gates"
```
If PowerShell refuses to activate the venv, run this once and try again:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pyyaml ruff pytest
python gates/gate.py --list
python gates/gate.py --lock
git init && git add . && git commit -m "kit: rules, phase skills, gates"
```

`--list` should print Phases 0–7. `--lock` freezes `gates/thresholds.yaml`. From now on,
if anyone (including the agent) lowers a threshold, every gate fails.

## Step 4 — Set up Antigravity

1. Use **File → Open Folder** to open `Untrap-main`.
2. In the agent settings, choose the mode where the agent **shows its plan for review**
   and **asks before running terminal commands**.
3. Select the `.venv` Python as the interpreter: Command Palette → "Python: Select
   Interpreter" → `.venv`.
4. Type `/` in the agent chat box. You should see `phase-0-foundation`, `phase-1-data` …
   `gate-check`. If they don't appear, see "Troubleshooting" below.

## Step 5 — Run Phase 0

Open a new agent conversation and type:

```
/phase-0-foundation
```

Then follow this loop. It's the same for every phase.

1. **Read the Implementation Plan.** Check that it only covers this phase. Approve it, or
   comment on it.
2. **Let it build.** Approve terminal commands as they come.
3. **Read the Walkthrough.** It ends with the gate table.
4. **Run the gate yourself:** `python gates/gate.py --phase 0`. Trust this output, not
   the chat.
5. **Do the manual checks** listed in `gates/signoffs/phase-0.yaml`. Fill them in like this:
   ```yaml
   review_mode:
     ok: true
     by: "Your Name"
     date: "2026-11-30"
     evidence: "Antigravity settings: review plans + ask before commands"
   ```
6. Re-run the gate. When it says **PASS** or **PASS_WITH_WARNINGS**, commit and tag:
   ```
   git add . && git commit -m "phase-0: pass" && git tag phase-0-pass
   ```
7. If it says **FAIL**, open a new conversation, type `/gate-check 0`, and choose
   which fixes to apply.

Then move on to `/phase-1-data`, `/phase-2-model`, and so on, one phase per new
conversation. `gates/PROGRESS.md` always shows where you are.

## What each phase needs from you

| Phase | Your manual work |
|---|---|
| 0 | Confirm the Antigravity review settings |
| 1 | Hand-check 50 random data rows (including 20 hard negatives); check dataset licences. You may need to accept a dataset download page. |
| 2 | Read the SHAP explanations for 30 predictions and look for shortcut words |
| 3 | Open each statute's official source (rbi.org.in, egazette.gov.in, indiacode.nic.in) and confirm the summary, section and date. Ask a faculty member to review if you can. |
| 4 | Install Tesseract when the agent asks |
| 5 | Read 5 generated dispute notices |
| 6 | Install Node.js; load the unpacked extension; try 5 real websites |
| 7 | Set the project up from a fresh clone on a second computer; rehearse the demo twice |

## Troubleshooting

- **The slash commands don't show up.** Make sure `.agents/skills/` is at the top of the
  opened folder, then reload the window. Older Antigravity versions read workflows
  instead: copy each `.agents/skills/<name>/SKILL.md` to `.agents/workflows/<name>.md`
  (very old builds use `.agent/workflows/`).
- **`python` is not found on Windows.** Reinstall Python with "Add to PATH" ticked, or
  use `py` instead of `python`.
- **The gate fails on `thresholds_locked`.** Someone edited `gates/thresholds.yaml`. Use
  `git diff gates/thresholds.yaml` to see the change. Revert it, or re-lock on purpose
  if *you* changed it.
- **The agent says it's done but the gate fails.** The gate wins. Use `/gate-check N`.
