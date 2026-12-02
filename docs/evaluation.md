# KIRA Evaluation & Benchmarks

## Methodology

`evaluation/evaluators/benchmark_runner.py` runs six scenarios through the full orchestrator. A scenario passes when:

- the task reaches `COMPLETED` with a non-empty answer, and
- the critic's verification score meets the scenario's threshold (0.90-0.95).

The critic score is not self-reported by the writer. It combines deterministic checks (did the steps succeed, were sources captured, does every number in the answer appear in the tool output) with an independent LLM review, and takes the stricter result.

The general-knowledge scenario (`BENCH-01`) uses no tools, so its answer is marked `UNVERIFIED` with score 0. It passes if an answer is produced.

## Latest live run

Model: Groq `openai/gpt-oss-120b`. Timestamp: 2026-12-02T05:52:53Z.

| ID | Scenario | Status | Duration | Critic score | Sources |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `BENCH-01` | Simple Question / Direct | **PASSED** | 1.04s | 0.0 | 0 |
| `BENCH-02` | Web Research & Citation Grounding | **PASSED** | 7.69s | 0.97 | 5 |
| `BENCH-03` | CSV Revenue & Anomaly Analysis | **PASSED** | 62.14s | 0.98 | 4 |
| `BENCH-04` | RAGForge Document Risk Retrieval | **PASSED** | 44.02s | 0.99 | 4 |
| `BENCH-05` | Safe Read-Only SQL Query | **PASSED** | 33.07s | 0.99 | 1 |
| `BENCH-06` | Multi-Tool Analysis + Research | **PASSED** | 96.2s | 0.97 | 9 |

**Result: 6/6 passed.** LLM output varies between runs. During development, live runs scored 3/6 to 5/6, and the failures exposed real bugs (wrong tool routing, poor search queries, an over-strict critic prompt), which were fixed.

## Running it

```bash
python -m evaluation.evaluators.benchmark_runner                     # offline, deterministic mock LLM
KIRA_BENCH_LLM=live python -m evaluation.evaluators.benchmark_runner   # real model from .env
```

The JSON report is written to `evaluation/reports/benchmark_report.json`.
