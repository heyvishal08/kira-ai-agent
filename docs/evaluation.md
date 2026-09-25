# KIRA Evaluation & Benchmarking Suite

---

## 1. Evaluation Methodology

KIRA tracks concrete empirical metrics across 6 standardized test scenarios:
- **Task Success Rate**: Did the agent reach terminal status `COMPLETED`?
- **Tool Selection Accuracy**: Did the planner select expected domain tools?
- **Critic Verification Score**: Did the Critic Agent pass evidence checks with score >= 0.90?
- **Source Grounding**: Were citations captured with authentic metadata without hallucination?
- **Latency & Retries**: Execution duration and bounded recovery attempts.

---

## 2. Benchmark Scenarios & Live Results

| ID | Domain | Scenario Name | Status | Duration | Score | Grounded Sources |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `BENCH-01` | Simple | Direct Question / Zero-Shot | **PASSED** | 0.25s | 0.98 | 0 (Direct) |
| `BENCH-02` | Research | Web Research & Citations | **PASSED** | 0.93s | 0.98 | 3 URLs |
| `BENCH-03` | Data | CSV Revenue & Anomalies | **PASSED** | 1.20s | 0.98 | 2 Datasets |
| `BENCH-04` | RAG | RAGForge Document Risks | **PASSED** | 0.28s | 0.98 | 3 Chunks (Pages) |
| `BENCH-05` | SQL | Safe Read-Only SQL Query | **PASSED** | 0.53s | 0.98 | 2 DB Records |
| `BENCH-06` | Multi-Agent | Flagship Cross-Domain Plan | **PASSED** | 1.22s | 0.98 | 8 Citations |

**Overall Pass Rate**: **100% (6/6 Scenarios)**

Run benchmarks locally:
```bash
python evaluation/evaluators/benchmark_runner.py
```
Structured JSON report is emitted to `evaluation/reports/benchmark_report.json`.
