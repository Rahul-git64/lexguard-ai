# Deploying LexGuard AI v2 (Private Source, Free Tier)

This guide deploys **LexGuard AI v2** with:
- **Frontend (`web/`)** on **Vercel** (free Hobby tier)
- **API (`deploy/api.Dockerfile`)** on **Render** (free Web Service), pulled from a **private GitHub Container Registry (GHCR)** image that you build locally.

> **Important:** Hosted mode has **no Ollama**. The backend's `/api/v2/config` omits `local` mode automatically, and the UI hides the "Private mode" toggle. Your GitHub repository stays **private** at all times.

> **Demo reminder:** **Render free sleeps after 15 minutes — open the API URL 2 minutes before a demo to wake it.**

---

## Why Render + Private GHCR (Host Comparison)

| Host | Free RAM | Private source / image? | Cold start / Sleep | Notes |
|---|---|---|---|---|
| **Render Free Web Service (Recommended)** | **512 MB** | **Yes** — deploys directly from a private GHCR Docker image using registry credentials (no public source) | Sleeps after **15 min** idle; ~30–60 s wake | No credit card required; simple dashboard; works with locally baked git-ignored model files |
| **Hugging Face Spaces (CPU Basic)** | 16 GB | **No (on free public Spaces)** — public Docker Spaces expose their Files tab (source + Dockerfile). Private Spaces require a paid plan or HF auth for visitors | Sleeps after 48 h idle | To avoid exposing source on HF Spaces, you must either pay for a private Space or push a prebuilt image without source — Render + private GHCR is cleaner on the free tier |
| **Fly.io** | 256 MB (free allowance) | Yes (private registry) | Auto-stop / cold start | Requires a credit card on file; 256 MB is too tight for LightGBM + ONNX (~350 MB RSS) |

Because `artifacts/model/` (LightGBM) and `artifacts/case_index/encoder/model_int8.onnx` are **git-ignored**, Render cannot build them from GitHub. Building the Docker image **locally on your laptop** (where those files already exist) and pushing it to a **private GHCR image** solves both privacy and model packaging in one step.

---

## Prerequisites (Human Creates These — Never Put Keys in Git)

1. **Docker Desktop** installed and running on your machine.
2. A **GitHub account** (with your private `Untrap-main` repo).
3. A **Render account** (free at https://render.com).
4. A **Vercel account** (free Hobby tier at https://vercel.com).

---

## Step 1 — Build the API Image Locally

Open PowerShell in `C:\Untrap-main` (make sure `artifacts/model/` and `artifacts/case_index/encoder/model_int8.onnx` are present — the build will fail fast if either is missing, or if any `.pdf` leaks in):

```powershell
cd C:\Untrap-main
docker build -f deploy/api.Dockerfile -t lexguard-api:latest .
```

Optional quick local check before pushing:

```powershell
docker run --rm -p 7860:7860 lexguard-api:latest
```

In another terminal, verify `http://127.0.0.1:7860/api/v2/health` returns `{"status":"ok",...}` and `http://127.0.0.1:7860/api/v2/config` does **not** include `"local"` in `llm_modes`. Press `Ctrl+C` to stop.

---

## Step 2 — Push to a Private GitHub Container Registry (GHCR) Image

1. On GitHub, go to **Settings → Developer settings → Personal access tokens → Tokens (classic)** → **Generate new token (classic)**.
2. Name it `lexguard-ghcr`, choose an expiration (e.g. 90 days), and check **only**:
   - `write:packages`
   - `read:packages`
3. Click **Generate token** and copy it to your clipboard. **Do not save this token in any file in the repo.**
4. Log in to GHCR in PowerShell (replace `<GITHUB_USERNAME>` with your GitHub username in **lowercase**):

```powershell
$env:GHCR_TOKEN = Read-Host -AsSecureString "Paste GHCR token"
$BSTR = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($env:GHCR_TOKEN)
$PLAIN = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($BSTR)
$PLAIN | docker login ghcr.io -u <GITHUB_USERNAME> --password-stdin
Remove-Variable PLAIN, BSTR; Remove-Item Env:GHCR_TOKEN
```

5. Tag and push the image:

```powershell
docker tag lexguard-api:latest ghcr.io/<GITHUB_USERNAME>/lexguard-api:latest
docker push ghcr.io/<GITHUB_USERNAME>/lexguard-api:latest
```

6. **Confirm privacy:** On GitHub, open your profile → **Packages** → `lexguard-api` → **Package settings**. Verify visibility is **Private** (GHCR packages are private by default).

---

## Step 3 — Deploy the API on Render (Free Tier)

1. Log in to **Render** (https://dashboard.render.com) → click **New +** → **Web Service**.
2. Choose **Deploy an existing image from a registry**.
3. **Image URL:** `ghcr.io/<GITHUB_USERNAME>/lexguard-api:latest`
4. **Credentials:** Click **Add Credential**:
   - Name: `ghcr-lexguard`
   - Username: `<GITHUB_USERNAME>`
   - Password / Token: paste your GHCR token (with `read:packages`).
5. **Instance Type:** **Free** (512 MB RAM).
6. **Environment Variables** (click **Add Environment Variable**):
   - `PORT` = `7860`
   - `LEXGUARD_CASE_DENSE` = `1` *(if you ever see out-of-memory restarts on 512 MB, change this to `0` to use BM25-only case search)*
   - **Do NOT add `LEXGUARD_INCLUDE_UNVERIFIED`** (leaving it absent ensures only human-checked cases are returned).
   - *(Later, when CC-6 hosted chat is enabled: add `GROQ_API_KEY` or `GEMINI_API_KEY` here — never in git.)*
7. Click **Create Web Service** and wait ~2 minutes for it to go live.
8. Copy your Render URL, e.g. `https://lexguard-api-xxxx.onrender.com`, and open `https://lexguard-api-xxxx.onrender.com/api/v2/health` in your browser to confirm `status: "ok"`.

---

## Step 4 — Deploy the Web App (`web/`) on Vercel (Free Tier)

1. Log in to **Vercel** → **Add New… → Project**.
2. Import your **private** `Untrap-main` GitHub repository.
3. Under **Configure Project**:
   - **Framework Preset:** `Next.js` (auto-detected)
   - **Root Directory:** click **Edit** and select `web`
4. Under **Environment Variables**, add:
   - `NEXT_PUBLIC_API_BASE` = `https://lexguard-api-xxxx.onrender.com` *(your exact Render URL from Step 3, no trailing slash)*
   - *(Do NOT set `NEXT_PUBLIC_USE_FIXTURES=1` — fixtures stay off in production.)*
5. Click **Deploy**.
6. Once deployed, copy your Vercel URL, e.g. `https://lexguard-ai.vercel.app`.

---

## Step 5 — Connect CORS on Render

1. Return to your **Render** Web Service → **Environment**.
2. Add:
   - `LEXGUARD_ALLOWED_ORIGINS` = `https://lexguard-ai.vercel.app` *(your exact Vercel URL; comma-separate if you also add a custom domain)*
3. Click **Save Changes** (Render will restart the service automatically).
4. Open your Vercel URL, paste a sample contract, and click **Mark it up** to verify end-to-end analysis!

---

## How to Redeploy After Updates

- **Frontend (`web/`) changes:** Push to your connected branch on GitHub — Vercel redeploys automatically.
- **API / model / verified cases changes:**
  1. Re-run Step 1 (`docker build -f deploy/api.Dockerfile -t lexguard-api:latest .`).
  2. Push the updated image (`docker tag ...` + `docker push ghcr.io/<GITHUB_USERNAME>/lexguard-api:latest`).
  3. On Render, click **Manual Deploy → Deploy latest image**.

---

## Optional: Local-Only Private Mode (Not Hosted)

If you want to run everything privately on your own laptop (with local Ollama for Private mode), run the API container locally and point `web/` to `http://127.0.0.1:7860`, or run the local FastAPI + Next.js dev servers per `docs/v2/API_RUN.md`. Ollama is **never** deployed in hosted mode.
