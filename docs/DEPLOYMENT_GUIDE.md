# KIRA — Free Portfolio Deployment Guide

This guide provides the **easiest, 100% free, zero-cost** method to deploy KIRA with a live public link for your portfolio, resume, and interviews.

---

## Architecture Overview

```mermaid
graph LR
    User[Recruiter / Visitor] -->|Visits Custom URL| Vercel[Vercel: Next.js 14 Frontend\nkira.vercel.app]
    Vercel -->|Proxies /api/*| Render[Render.com: FastAPI Backend\nkira-backend.onrender.com]
    Render --> Groq[Groq LPU API: gpt-oss-120b]
    Render --> DB[(SQLite / PostgreSQL + pgvector)]
```

---

## Step 1: Push Code to GitHub

If your project is not yet in a GitHub repository:

```bash
git init
git add .
git commit -m "feat: KIRA autonomous AI task agent production release"
git branch -M main
git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/kira-ai-agent.git
git push -u origin main
```

---

## Step 2: Deploy Backend to Render (100% Free)

1. Go to [render.com](https://render.com) and sign up / log in with GitHub.
2. Click **New +** → **Web Service**.
3. Select your GitHub repository (`kira-ai-agent`).
4. Configure the settings:
   - **Name**: `kira-backend` (or your choice)
   - **Region**: Oregon (US West) or Frankfurt (EU)
   - **Branch**: `main`
   - **Root Directory**: Leave blank (uses root)
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r backend/requirements.txt`
   - **Start Command**: `uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT`
   - **Instance Type**: **Free** ($0/month)
5. Under **Environment Variables**, click **Add Environment Variable**:
   - `GROQ_API_KEY` = `your_groq_api_key_here`
   - `APP_ENV` = `production`
   - `DATABASE_URL` = `sqlite+aiosqlite:///./data/kira.db`
   - `CORS_ORIGINS` = `*`
6. Click **Deploy Web Service**.
7. In ~2 minutes, Render will provide your live backend URL:
   `https://kira-backend-xxxx.onrender.com`
   *(Test it in your browser: `https://kira-backend-xxxx.onrender.com/api/health` should return `{"status": "healthy"}`)*

> [!TIP]
> **Free Tier Sleep Behavior**: Render's free tier spins down after 15 minutes of inactivity. When a user visits your portfolio, the first request takes ~30–45 seconds to wake up, and subsequent requests are instant. To keep it awake 24/7 for free, you can use a free uptime monitor like [UptimeRobot](https://uptimerobot.com) to ping `https://your-backend.onrender.com/api/health` every 10 minutes.

---

## Step 3: Deploy Frontend to Vercel (100% Free)

1. Go to [vercel.com](https://vercel.com) and log in with GitHub.
2. Click **Add New...** → **Project**.
3. Import your `kira-ai-agent` repository.
4. In the configuration screen:
   - **Project Name**: `kira-agent` (will become `https://kira-agent.vercel.app`)
   - **Framework Preset**: `Next.js` (auto-detected)
   - **Root Directory**: Click **Edit** and select **`frontend`** (Important!)
5. Expand **Environment Variables**:
   - Key: `BACKEND_API_URL`
   - Value: `https://kira-backend-xxxx.onrender.com` *(your Render URL from Step 2, without a trailing slash)*
6. Click **Deploy**.
7. In ~1 minute, Vercel will give you a live production URL:
   `https://kira-agent.vercel.app`

---

## Step 4: Verify Your Live Deployment

1. Open your Vercel URL in your browser.
2. The top-right header should display:
   - `GROQ`
   - `SQL`
   - Active status indicator
3. Click the **"1-Click Demo"** button or click **"Launch Demo"** on the Autonomous Data Analyst card.
4. Watch KIRA decompose the plan, execute sandboxed analysis, run Critic verification, and stream the live dossier!

---

## Alternative Free Option: Railway (Instant & Zero Cold-Starts)

If you prefer zero cold-start wakeups:
1. Go to [railway.app](https://railway.app).
2. Click **New Project** → **Deploy from GitHub repo**.
3. Railway automatically detects Python and grants a free monthly usage allowance ($5 credit per month, enough for thousands of demo runs).
4. Add `GROQ_API_KEY` in Railway variables, and connect to Vercel the exact same way.
