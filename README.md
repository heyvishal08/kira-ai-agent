# KIRA — Autonomous AI Task Agent

<div align="center">

![KIRA: an AI agent that checks its own work](docs/assets/kira-cover.png)

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org/)
[![LLM](https://img.shields.io/badge/LLM-Groq-f55036.svg)](https://groq.com/)
[![Tests](https://img.shields.io/badge/tests-44_passing-success.svg)](backend/tests/)
[![Live Demo](https://img.shields.io/badge/Live_Demo-Vercel-000000.svg?logo=vercel&logoColor=white)](https://frontend-beryl-phi.vercel.app/)
[![API Docs](https://img.shields.io/badge/API_Docs-Swagger-009688.svg?logo=fastapi&logoColor=white)](https://kira-backend-e61h.onrender.com/api/docs)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Describe a goal. KIRA plans it, runs real tools, checks its own answer against the evidence, and shows you the sources.**

[Live demo](https://frontend-beryl-phi.vercel.app/) · [API docs](https://kira-backend-e61h.onrender.com/api/docs) · [How it works](#how-it-works) · [Tools](#tools) · [Benchmarks](#benchmarks) · [Quickstart](#quickstart)

</div>

> The live backend runs on Render's free tier and sleeps when idle, so the first request can take ~30 seconds.

---

## What it does

Ask something like *"Analyze sales_q3.csv and find which region drove the Q3 revenue drop"*. KIRA will:

1. **Plan** — an LLM turns the goal into ordered steps, each bound to a tool.
2. **Execute** — tools actually run: Pandas on the CSV, a read-only SQL query, document search, a web search.
3. **Draft** — the LLM writes an answer using *only* the tool output it was given.
4. **Verify** — a critic checks the draft. Every number must appear in the tool output (deterministic check), and a second LLM pass reviews each claim. If it finds problems, KIRA rewrites the answer once using the critic's feedback.
5. **Deliver** — the answer, its key findings, the verdict (Verified / Needs review / Could not verify) and every source, streamed live to the UI.

When a tool fails or the evidence doesn't cover the question, KIRA says so instead of filling the gap: the step is marked failed, the verdict drops, and the answer states what is missing.

## How it works

```mermaid
graph TD
    Goal(["User goal"]) --> Intent["Intent analyzer"]
    Intent --> Planner["Planner (LLM, structured output)"]
    Planner --> Loop

    subgraph Loop ["Execution loop"]
        Step["Next plan step"] --> Gate{"Needs approval?"}
        Gate -->|"email / write, approval on"| Wait["Pause for human approval"]
        Wait -->|approved| Run
        Gate -->|no| Run["Run tool (timeout, input validation)"]
        Run -->|"recoverable error"| Retry["Recovery manager: classify + retry once"]
        Retry --> Run
        Run --> Obs["Observations + sources"]
    end

    Obs --> Draft["Writer drafts answer from observations only"]
    Draft --> Critic["Critic: numeric grounding check + LLM review"]
    Critic -->|"needs retry"| Revise["Rewrite once with critic feedback"]
    Revise --> Critic
    Critic --> Out(["Answer + verdict + sources, streamed over SSE"])
```

Key files:

| Piece | Where |
| :--- | :--- |
| Orchestration loop, retries, drafting | [`backend/app/agents/orchestrator.py`](backend/app/agents/orchestrator.py) |
| Critic (grounding check + LLM review) | [`backend/app/agents/critic.py`](backend/app/agents/critic.py) |
| Planner / intent analysis | [`backend/app/agents/planner.py`](backend/app/agents/planner.py), [`intent_analyzer.py`](backend/app/agents/intent_analyzer.py) |
| Tools and registry | [`backend/app/tools/`](backend/app/tools/) |
| Document retrieval (RAGForge) | [`backend/app/rag/`](backend/app/rag/) |
| Live progress stream (SSE) | [`backend/app/api/stream.py`](backend/app/api/stream.py) |
| Frontend | [`frontend/`](frontend/) (Next.js 14, Tailwind) |

## Tools

| Tool | What it really does | Safety |
| :--- | :--- | :--- |
| `python_analysis` | Loads a CSV with Pandas, computes stats, quarter-over-quarter change by region, anomalies, and a chart. Can also run user code in a subprocess. | Import blocklist (`os`, `subprocess`…), timeout |
| `sql_tool` | Maps common questions to SQL and runs it on an in-memory **sample** orders database. | Only `SELECT`/`WITH`; mutations rejected |
| `ragforge_retriever` | Searches indexed documents and returns chunks with page numbers. Embeddings are a lightweight local hashing model (swappable). | Read-only |
| `web_search` | Tavily (if `TAVILY_API_KEY` is set), else DuckDuckGo instant answers, else Wikipedia search. Returns real URLs. Fails if nothing is found. | Read-only |
| `file_analyzer` | Inspects uploaded CSV / JSON / text files: rows, columns, types, missing values. | Read-only |
| `github_analyzer` | Reads a public repo through the GitHub API: languages, layout, manifests, and debt signals (no tests, no CI, no licence…). | Read-only; set `GITHUB_TOKEN` for higher rate limits |
| `report_generator` | Formats findings into a Markdown report. | Writes to artifact store |
| `email_tool` | Sends via SMTP if configured, otherwise saves an HTML preview. | Needs approval when approval mode is on |
| `system_terminal` | Runs a PowerShell command quoted in the request, or a built-in inspection command (system info, directory listing). | Destructive commands blocked; needs approval when approval mode is on |

### Sample data

The demos run on files that ship with the repo in [`backend/sample_data/`](backend/sample_data/) and are loaded automatically at startup:

- `sales_q3.csv` — a seeded synthetic sales dataset (Apr–Sep 2025) in which Region A loses about 60% of its revenue in Q3. The analysis tool computes that drop from the rows; nothing is pre-written.
- `Annual_Report_2025.pdf` — a four-page annual report for a **fictional** company, used to demo page-level citations.

You can upload your own files on the Documents page.

## Benchmarks

[`evaluation/evaluators/benchmark_runner.py`](evaluation/evaluators/benchmark_runner.py) runs six scenarios end to end (direct question, web research, CSV analysis, document retrieval, SQL, and a multi-tool task). A scenario passes if the task completes and the critic's score meets its threshold.

```bash
python -m evaluation.evaluators.benchmark_runner                    # offline, deterministic mock LLM
KIRA_BENCH_LLM=live python -m evaluation.evaluators.benchmark_runner  # real model from .env
```

Latest live run (Groq `openai/gpt-oss-120b`, Dec 2026): **6/6 passed** (full table in [`docs/evaluation.md`](docs/evaluation.md)). Earlier live runs during development scored 3/6 to 5/6, and those failures led to fixes in query building, tool routing and the critic prompt. LLM output varies, so expect some run-to-run variance.

The general-knowledge scenario ("What is the capital of France…") uses no tools. Its answer is marked **Unverified** by design, because there is nothing to check it against.

## Quickstart

**Requirements:** Python 3.11+ (tested on 3.13), Node.js 18+, a free [Groq API key](https://console.groq.com).

```bash
git clone https://github.com/heyvishal08/kira-ai-agent.git
cd kira-ai-agent
cp .env.example .env            # add GROQ_API_KEY

python -m venv backend/.venv
source backend/.venv/bin/activate   # Windows: backend\.venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --port 8000

cd frontend && npm install && npm run dev   # http://localhost:3000
```

On Windows, `dev.bat` starts both. With Docker: `docker compose up --build` (uses PostgreSQL + pgvector).

Optional environment variables: `TAVILY_API_KEY` (better web research), `GITHUB_TOKEN` (GitHub API rate limit), SMTP settings for real email.

## Tests

```bash
pytest backend/tests -q
```

44 tests cover the API, tools, SQL safety, the Python sandbox, document retrieval, the critic's grounding checks, and a full orchestrator run against a mock LLM. Network-dependent tools are tested with stubs.

## Limitations and next steps

- **Search quality without Tavily** is limited to Wikipedia and DuckDuckGo instant answers, so niche or very recent topics often come back as "insufficient evidence".
- **SQL** uses keyword-matched templates on a sample database, not free-form text-to-SQL on your own database.
- **Embeddings** are a lightweight local hashing model; swapping in a real embedding model would improve retrieval.
- **Specialized sub-agents and the 3-tier memory module** (`backend/app/agents/specialized/`, `backend/app/memory/`) are implemented and tested but not yet wired into the main loop.
- **Tool retries** are limited to one per step, and answer revision to one pass, to keep latency reasonable.

## License

MIT — see [LICENSE](LICENSE).
