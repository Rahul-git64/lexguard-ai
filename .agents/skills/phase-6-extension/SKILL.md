---
name: phase-6-extension
description: Phase 6 (Sprint 3) of UnTrap. Builds the silent-by-default Manifest V3 Chrome extension with a Shadow DOM toast, wires PDF/image upload and verified actions into the Next.js web app, and adds a Playwright eval. Use when the human types /phase-6-extension.
---

# Phase 6 — Sprint 3: Silent Chrome extension & web UI

**Goal:** UnTrap is invisible on safe pages and speaks up only on Grade D/F traps, at the
point of consent, without sending page content anywhere except the local backend.
Proposal: §7 Sprint 3, §9.

## Preconditions
`python gates/gate.py --phase 5` must be PASS / PASS_WITH_WARNINGS. Backend core frozen.

## Tasks
1. `extension/` (TypeScript, Manifest V3, built with Vite or esbuild):
   - `manifest.json`: permissions only `storage`, `activeTab`, `scripting`;
     `host_permissions` only `http://localhost:8000/*` (and `127.0.0.1`). No remote code,
     no CDNs, no analytics.
   - Content script: debounced (300 ms) `MutationObserver` on checkout modals, T&C
     containers, consent checkboxes and dialogs; extract candidate text; SHA-256 hash;
     skip hashes already scanned this session.
   - Background service worker: calls `POST /api/v1/scan`; handles backend-offline
     silently (no error popups on users' pages).
   - Toast in a closed Shadow DOM: shown **only** for grade D or F. Monochrome, corner,
     dismissible, keyboard accessible. Buttons: Inspect SHAP, Copy Dispute Notice,
     Arm 48h Kill-Switch (opens a confirm step; calls `/actions/{id}/confirm` only on click).
2. Fixtures `extension/fixtures/predatory_checkout.html` and `safe_saas.html`, plus a
   refused (injection) page and a Grade C page. Serve them locally during eval.
3. `extension` `npm run eval`: Playwright launches Chromium with the unpacked extension,
   loads each fixture 20 times, records toast appearance and time from DOM-ready to toast,
   counts scan requests per hash, and records every network request host. Writes
   `reports/extension_eval.json` per `gates/REPORT_SCHEMAS.md`.
4. `web/` (Next.js 14): Upload PDF / Image → `/api/v1/scan/file`; show grade, flagged
   clauses with page numbers, SHAP token chips, grounded statutes (with official links from
   the statute YAML), `planned_actions` with their verification status, and confirm
   buttons. Show the disclaimer.
5. Ensure `npm --prefix web run build` and `npm --prefix extension run build` pass.

## Quality bar
Toast on predatory fixture every run, p95 < 300 ms · zero toasts on safe / refused /
A–C pages · zero duplicate scans · zero non-localhost requests · minimal permissions ·
both builds green · backend E2E still 15/15.

## Gate
Run `python gates/gate.py --phase 6`. Walkthrough: gate table, screenshots of the toast
and the web report (use the browser agent), and steps for the human to load the unpacked
extension and try 5 real sites for the `real_sites` sign-off. Stop.
