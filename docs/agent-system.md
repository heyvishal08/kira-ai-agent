# KIRA Agent Orchestrator & Multi-Agent Architecture

> **Tagline**: Plan. Execute. Verify. Deliver.  
> **Philosophy**: Evidence-first execution with automated critic verification.

---

## 1. Orchestrated Execution Flow

KIRA rejects black-box single-turn chat completion in favor of an explicit, state-machine driven orchestration loop:

```
USER GOAL
    ↓
Intent Analyzer (Classifies domain, modalities, multi-agent necessity)
    ↓
Planner Engine (Synthesizes minimal sufficient PlanSchema)
    ↓
Tool Selector & Permission Gateway (READ, ANALYZE, WRITE, EXTERNAL_ACTION)
    ↓
Tool Execution Harness (Sandboxed execution, timeouts, structured outputs)
    ↓
Observation & Provenance Capture (Retains raw rows, citations, metrics)
    ↓
Critic / Verification Agent (Evaluates numerical consistency & evidence grounding)
    ↓
[NEEDS_RETRY] ──→ Recovery Manager (Classifies fault, adjusts args, backoff retry)
    ↓
[PASS]
    ↓
Response Synthesizer (Executive Summary, Key Findings, Traceable Citations)
    ↓
Delivery & Telemetry Logging
```

---

## 2. Specialized Multi-Agent Roles

When objectives span multiple analytical domains, KIRA orchestrates specialized sub-agents:

| Agent | Core Focus | Primary Tools |
| :--- | :--- | :--- |
| **ResearchAgent** | Live web search, trend extraction, URL validation | `web_search` |
| **DataAnalystAgent** | Statistical distributions, aggregations, charts, anomaly detection | `python_analysis` |
| **RAGAgent** | Semantic search across indexed filings, policy PDFs, and CSVs | `ragforge_retriever` |
| **SQLAgent** | Read-only SQL generation, schema verification, safe execution | `sql_tool` |
| **CodeAgent** | Architectural inspection, dependency audits, technical debt review | `github_analyzer` |
| **CriticAgent** | Empirical verification, numerical cross-checking, source validation | Internal Verification Engine |
| **WriterAgent** | Formal report compilation, Markdown formatting, citation linking | `report_generator` |

---

## 3. Human-in-the-Loop Gateway

Whenever an action is classified with elevated risk:
- `WRITE` (Persistent file or database mutations)
- `EXTERNAL_ACTION` (Dispatching external notifications or third-party webhooks)

The Agent Orchestrator halts execution, transitions the task state to `WAITING_FOR_APPROVAL`, logs an `APPROVAL_REQUIRED` event, and waits for user intervention via:
- `POST /api/tasks/{task_id}/approve`
- `POST /api/tasks/{task_id}/reject`
