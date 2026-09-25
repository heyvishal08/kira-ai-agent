# KIRA Tool Registry & Sandboxed Execution Harness

## 1. Tool Protocol

Every tool registered in KIRA implements the `BaseTool` specification:
- `name`: Unique machine-readable tool identifier
- `description`: Detailed semantic description for LLM selection
- `category`: `ToolCategory` (RESEARCH, DATA_ANALYSIS, DATABASE, RETRIEVAL, FILE_SYSTEM, CODE, REPORT)
- `risk_level`: `ActionRiskLevel` (READ, ANALYZE, GENERATE, WRITE, EXTERNAL_ACTION, DESTRUCTIVE)
- `timeout_seconds`: Strict timeout barrier
- `input_model`: Strongly-typed Pydantic validation schema
- `execute()`: Async execution method returning `ToolResultSchema`

---

## 2. Catalog of Registered Tools

| Tool Name | Category | Risk Level | Timeout | Key Capabilities |
| :--- | :--- | :--- | :--- | :--- |
| `file_analyzer` | FILE_SYSTEM | READ | 20s | Inspects uploaded CSV, JSON, and document formats with schema detection |
| `python_analysis` | DATA_ANALYSIS | ANALYZE | 25s | Isolated Pandas compute, descriptive statistics, anomaly detection, Matplotlib plots |
| `sql_tool` | DATABASE | READ | 15s | Read-only SQL query execution against relational schema with AST validation |
| `ragforge_retriever` | RETRIEVAL | READ | 25s | Dense vector search across institutional filings with page provenance |
| `web_search` | RESEARCH | READ | 20s | Live search with URL citations, snippet scraping, and recency verification |
| `github_analyzer` | CODE | READ | 25s | Repository architecture inspection, dependency checks, technical debt audit |
| `report_generator` | REPORT | GENERATE | 15s | Executive summary compilation, Markdown/HTML rendering, findings synthesis |

---

## 3. Sandboxing & Timeout Enforcement

All tool executions are wrapped inside:
```python
result = await asyncio.wait_for(
    tool.execute(task_id, validated_input),
    timeout=float(tool.timeout_seconds),
)
```
If a tool exceeds its timeout threshold, `RecoveryManager` captures the event, logs the error, and adjusts parameters to retry or gracefully fail without blocking the main event loop.
