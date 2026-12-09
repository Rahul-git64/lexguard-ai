# Vercel Configuration Notes (`web/`)

The Next.js 16 frontend in `web/` deploys directly to Vercel with no custom `vercel.json` needed:

1. **Root Directory:** `web`
2. **Framework Preset:** Next.js (auto-detected)
3. **Build Command:** `npm run build` (default)
4. **Environment Variables:**
   - `NEXT_PUBLIC_API_BASE` = your deployed Render API URL (e.g. `https://lexguard-api.onrender.com`, no trailing slash)
   - `NEXT_PUBLIC_USE_FIXTURES` = leave unset or `0` (never enable fixture fallback in production)

See `../DEPLOY.md` for full end-to-end deployment instructions.
