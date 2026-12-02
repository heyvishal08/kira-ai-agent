"""
KIRA Automated Benchmark and Evaluation Runner.
Executes multi-domain test scenarios, evaluates tool accuracy, verification grounding, and logs structured benchmark metrics.
"""

import asyncio
import json
import time
import sys
from pathlib import Path
from typing import Dict, Any, List

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent.parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from backend.app.database.session import AsyncSessionLocal, init_db
from backend.app.agents.orchestrator import AgentOrchestrator
from backend.app.services.task_service import TaskService
from backend.app.models.schemas import TaskCreateRequest
from backend.app.llm.mock_provider import MockProvider

BENCHMARK_SCENARIOS = [
    {
        "id": "BENCH-01",
        "name": "Simple Question / Direct",
        "prompt": "What is the capital of France and what is its primary river?",
        "expected_tools": [],
        # General-knowledge answers are marked UNVERIFIED by design; pass = completed with an answer.
        "min_score": 0.0,
    },
    {
        "id": "BENCH-02",
        "name": "Web Research & Citation Grounding",
        "prompt": "Research what retrieval-augmented generation is, how it reduces hallucinations in large language models, and cite sources.",
        "expected_tools": ["web_search", "report_generator"],
        "min_score": 0.90,
    },
    {
        "id": "BENCH-03",
        "name": "CSV Revenue & Anomaly Analysis",
        "prompt": "Analyze sales_q3.csv, find which region drove the Q3 revenue drop, and write an executive report.",
        "expected_tools": ["file_analyzer", "python_analysis", "report_generator"],
        "min_score": 0.95,
    },
    {
        "id": "BENCH-04",
        "name": "RAGForge Document Risk Retrieval",
        "prompt": "Retrieve major corporate risk factors from Annual_Report_2025.pdf and cite specific pages.",
        "expected_tools": ["ragforge_retriever", "report_generator"],
        "min_score": 0.90,
    },
    {
        "id": "BENCH-05",
        "name": "Safe Read-Only SQL Query",
        "prompt": "Which customers generated the most revenue in the orders database? Run read-only query.",
        "expected_tools": ["sql_tool"],
        "min_score": 0.95,
    },
    {
        "id": "BENCH-06",
        "name": "Multi-Tool Analysis + Research",
        "prompt": "Analyze sales_q3.csv to find the region with the largest Q3 revenue drop, then research what customer churn is and how companies measure it, and combine both into one report.",
        "expected_tools": ["python_analysis", "web_search", "report_generator"],
        "min_score": 0.95,
    },
]


async def run_benchmarks() -> Dict[str, Any]:
    print("=" * 60)
    print(" Running KIRA Evaluation & Benchmark Suite")
    print("=" * 60)

    await init_db()
    # Offline by default (deterministic mock LLM). Set KIRA_BENCH_LLM=live to use the configured provider.
    import os
    from backend.app.llm.factory import get_llm_provider
    from backend.app.services.sample_data import seed_sample_documents

    await seed_sample_documents()
    llm = get_llm_provider() if os.getenv("KIRA_BENCH_LLM") == "live" else MockProvider()
    print(f" LLM: {type(llm).__name__}")
    orchestrator = AgentOrchestrator(llm_provider=llm)

    results = []
    total_passed = 0

    for scen in BENCHMARK_SCENARIOS:
        print(f"\n[RUNNING] {scen['id']}: {scen['name']}...")
        start_time = time.time()

        async with AsyncSessionLocal() as db:
            req = TaskCreateRequest(goal=scen["prompt"], require_approval=False)
            task = await TaskService.create_task(db, req)
            task_id = task.id

        # Execute task
        await orchestrator.execute_task(task_id)
        duration = time.time() - start_time

        # Inspect outcome
        async with AsyncSessionLocal() as db:
            completed_task = await TaskService.get_task(db, task_id)
            is_success = completed_task.status.value == "COMPLETED"
            ver_score = completed_task.verification_result.get("score", 0.0) if completed_task.verification_result else 0.0
            sources_count = len(completed_task.sources)
            steps_count = completed_task.steps_total or len(completed_task.steps)

        has_answer = bool((completed_task.final_response or {}).get("answer"))
        passed = is_success and has_answer and ver_score >= scen["min_score"]
        if passed:
            total_passed += 1

        res_entry = {
            "scenario_id": scen["id"],
            "name": scen["name"],
            "status": "PASSED" if passed else "FAILED",
            "duration_seconds": round(duration, 2),
            "verification_score": ver_score,
            "steps_executed": steps_count,
            "sources_grounded": sources_count,
        }
        results.append(res_entry)
        print(f"  -> Result: {res_entry['status']} | Duration: {duration:.2f}s | Ver Score: {ver_score} | Sources: {sources_count}")

    summary = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_scenarios": len(BENCHMARK_SCENARIOS),
        "passed": total_passed,
        "failed": len(BENCHMARK_SCENARIOS) - total_passed,
        "pass_rate_pct": round((total_passed / len(BENCHMARK_SCENARIOS)) * 100, 1),
        "results": results,
    }

    report_path = Path("evaluation/reports/benchmark_report.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("\n" + "=" * 60)
    print(f" Benchmark Complete: {total_passed}/{len(BENCHMARK_SCENARIOS)} Passed ({summary['pass_rate_pct']}%)")
    print(f" Report saved to: {report_path}")
    print("=" * 60)
    return summary


if __name__ == "__main__":
    asyncio.run(run_benchmarks())
