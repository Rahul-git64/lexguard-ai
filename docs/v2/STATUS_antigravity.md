# STATUS — Antigravity

## Task AG-4 — Deployment setup (9 Dec 2026)

### What was built
1. **API container (`deploy/api.Dockerfile`, `deploy/requirements-api.txt`, `.dockerignore`):**
   - `python:3.13-slim`, non-root `appuser`, `libgomp1` + `tesseract-ocr` for photo OCR, runtime-only deps (`onnxruntime` only — **no `torch`** / `sentence-transformers`), runs `uvicorn` on `$PORT` (default `7860`) with `/api/v2/health` `HEALTHCHECK`.
   - Copies `backend/`, `ml_engine/`, `data_pipeline/`, `artifacts/model/`, `artifacts/case_index/` (including `encoder/model_int8.onnx`), `legal/kg/`, `legal/statutes/`, and `data/cases/` metadata/text.
   - Build fails fast if `artifacts/model/` or `model_int8.onnx` is missing, or if any `.pdf` leaks in. `.dockerignore` excludes `data/cases/*/original.*`, `review_pdfs/`, `data/inbox/`, `docs/`, `*.pdf`, `.venv/`, `.claude/`, `notebooks/`, `web/`, `tests/`.
2. **Hosting & guides (`deploy/DEPLOY.md`, `deploy/web/README.md`, `deploy/.env.example`):**
   - Compares Render Free (recommended, 512 MB RAM, private GHCR image), Hugging Face Spaces, and Fly.io.
   - Click-by-click steps to build locally, push to a **private GHCR image** (token never saved in files), deploy on Render Free + Vercel Hobby (`web/`, `NEXT_PUBLIC_API_BASE`, no fixtures), configure `LEXGUARD_ALLOWED_ORIGINS`, keep `LEXGUARD_INCLUDE_UNVERIFIED` absent/0, and wake Render 2 min before demos. Hosted mode has no Ollama.

### Local Docker verification & RSS (`lexguard-api:latest`, size `1.64 GB`)
- **Container checks:** `USER=appuser`, `PDFS=0`, `TORCH=False`, `LEAKS=[]`, `ONNX=True`, `LGBM=True`, Docker health = `healthy`, `/api/v2/config` `llm_modes=[]` (no `local`).
- **Peak RSS (`LEXGUARD_CASE_DENSE=1`, well under 450 MiB):**
  - (a) Idle: `165.9 MiB` (`docker stats`) / `171.1 MiB` (cgroup peak)
  - (b) Text analyze + case search: `264.0 MiB` / `270.6 MiB`
  - (c) PDF analyze: `252.8 MiB` / `270.6 MiB`
  - (d) Photo OCR analyze: `252.8 MiB` / `270.6 MiB`
  - Stress test with ONNX dense encoder active (`3` case matches): `326.3 MiB` (`docker stats`).
- **E2E (`npm run test:e2e` against Docker container):** PASS (all checks passed, including text, PDF, and photo OCR).
- **Part 1 fix (`8e7f31b`):** Case detail verified stamp updated to `CHECKED BY TEAM` per `DECISIONS.md`; typecheck/lint/build PASS.
