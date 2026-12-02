"""
Evaluations REST API router for benchmarking scenarios and agent accuracy metrics.
"""

from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from backend.app.database.session import get_db
from backend.app.models.evaluation import EvaluationScenario, EvaluationRun

router = APIRouter(prefix="/evaluations", tags=["Evaluations"])

STANDARD_SCENARIOS = [
    {
        "id": "scen-01-simple",
        "name": "Direct Question / Zero-Shot",
        "category": "simple",
        "goal_prompt": "What is the capital of France and what is its primary river?",
        "expected_tools": [],
    },
    {
        "id": "scen-02-web",
        "name": "Web Market Research",
        "category": "research",
        "goal_prompt": "Research what retrieval-augmented generation is, how it reduces hallucinations in large language models, and cite sources.",
        "expected_tools": ["web_search", "report_generator"],
    },
    {
        "id": "scen-03-csv",
        "name": "CSV Revenue Analysis",
        "category": "data_analysis",
        "goal_prompt": "Analyze sales_q3.csv, calculate total revenue, detect anomalous drops, and generate an executive summary.",
        "expected_tools": ["file_analyzer", "python_analysis", "report_generator"],
    },
    {
        "id": "scen-04-rag",
        "name": "RAG Document Retrieval",
        "category": "rag",
        "goal_prompt": "Retrieve the principal risk factors reported in Annual_Report_2025.pdf and cite specific pages.",
        "expected_tools": ["ragforge_retriever", "report_generator"],
    },
    {
        "id": "scen-05-sql",
        "name": "Safe SQL Query",
        "category": "sql",
        "goal_prompt": "Which customers generated the most revenue in the orders database? Run a read-only query.",
        "expected_tools": ["sql_tool"],
    },
    {
        "id": "scen-06-github",
        "name": "GitHub Codebase Inspection",
        "category": "github",
        "goal_prompt": "Analyze https://github.com/tiangolo/fastapi and identify technical debt signals.",
        "expected_tools": ["github_analyzer", "report_generator"],
    },
]


@router.get("")
async def get_evaluations(db: AsyncSession = Depends(get_db)):
    """Returns evaluation test suite scenarios and benchmark metrics."""
    stmt = select(EvaluationRun).order_by(desc(EvaluationRun.executed_at)).limit(20)
    result = await db.execute(stmt)
    runs = result.scalars().all()

    return {
        "scenarios": STANDARD_SCENARIOS,
        "runs": [
            {
                "id": r.id,
                "scenario_id": r.scenario_id,
                "task_id": r.task_id,
                "status": r.status,
                "duration_seconds": r.duration_seconds,
                "step_count": r.step_count,
                "verification_passed": r.verification_passed,
                "source_grounding_score": r.source_grounding_score,
                "executed_at": r.executed_at,
            }
            for r in runs
        ],
        "summary": {
            "total_scenarios": len(STANDARD_SCENARIOS),
            "benchmark_status": "Ready",
        },
    }
