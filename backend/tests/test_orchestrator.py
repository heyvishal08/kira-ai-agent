"""
Integration and unit tests for KIRA Agent Orchestrator, Intent Analyzer, and Planner.
"""

import pytest
import asyncio
from backend.app.database.session import AsyncSessionLocal
from backend.app.llm.mock_provider import MockProvider
from backend.app.agents.intent_analyzer import IntentAnalyzer
from backend.app.agents.planner import PlannerEngine
from backend.app.agents.orchestrator import AgentOrchestrator
from backend.app.services.task_service import TaskService
from backend.app.models.schemas import TaskCreateRequest
from backend.app.models.enums import TaskStatus


@pytest.mark.asyncio
async def test_intent_analyzer_classifications():
    provider = MockProvider()
    analyzer = IntentAnalyzer(provider)

    res_csv = await analyzer.analyze("Analyze sales.csv and detect revenue anomalies")
    assert res_csv.category == "data_analysis"
    assert "python_analysis" in res_csv.suggested_tools

    res_search = await analyzer.analyze("Research Data Analyst job trends in India")
    assert res_search.category == "research"
    assert "web_search" in res_search.suggested_tools

    res_rag = await analyzer.analyze("What are the key risk factors in Annual_Report.pdf?")
    assert res_rag.category == "rag"
    assert "ragforge_retriever" in res_rag.suggested_tools

    res_sql = await analyzer.analyze("Query database to find top 5 customers by revenue")
    assert res_sql.category == "sql"
    assert "sql_tool" in res_sql.suggested_tools


@pytest.mark.asyncio
async def test_planner_creates_valid_plan():
    provider = MockProvider()
    analyzer = IntentAnalyzer(provider)
    planner = PlannerEngine(provider)

    goal = "Analyze revenue drops in sales.csv"
    intent = await analyzer.analyze(goal)
    plan = await planner.create_plan(goal, intent)

    assert plan.goal == goal
    assert len(plan.steps) >= 2
    assert plan.steps[0].id == 1
    assert plan.steps[1].id == 2


@pytest.mark.asyncio
async def test_orchestrator_full_task_lifecycle():
    mock_llm = MockProvider()
    orchestrator = AgentOrchestrator(llm_provider=mock_llm)

    async with AsyncSessionLocal() as db:
        # 1. Create Task in DB
        req = TaskCreateRequest(
            goal="Analyze the Q3 sales dataset and identify revenue problems.",
            preferred_tools=["file_analyzer", "python_analysis", "report_generator"],
            require_approval=False,
        )
        task = await TaskService.create_task(db, req)
        task_id = task.id
        assert task.status == TaskStatus.PENDING

    # 2. Run Orchestrator execution
    await orchestrator.execute_task(task_id)

    # 3. Verify Final State
    async with AsyncSessionLocal() as db:
        final_task = await TaskService.get_task(db, task_id)
        assert final_task is not None
        assert final_task.status == TaskStatus.COMPLETED
        assert final_task.steps_total >= 2
        assert len(final_task.events) >= 5
        assert final_task.verification_result is not None
        assert final_task.verification_result["status"] == "PASS"
        assert final_task.final_response is not None
        assert len(final_task.final_response["key_findings"]) >= 1
        assert len(final_task.sources) >= 1
