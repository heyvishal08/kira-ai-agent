"""
Integration and unit tests for KIRA Multi-Agent System, Memory Policy, Critic, and Recovery.
"""

import pytest
from backend.app.database.session import AsyncSessionLocal
from backend.app.memory.manager import memory_manager, MemoryPolicy
from backend.app.models.enums import MemoryType, TaskStatus
from backend.app.agents.critic import CriticAgent
from backend.app.services.recovery_manager import RecoveryManager, FaultClassification
from backend.app.agents.orchestrator import AgentOrchestrator
from backend.app.llm.mock_provider import MockProvider
from backend.app.services.task_service import TaskService
from backend.app.models.schemas import TaskCreateRequest


@pytest.mark.asyncio
async def test_memory_policy_and_layers():
    async with AsyncSessionLocal() as db:
        # 1. Short-term memory
        memory_manager.append_short_term("task_mem_1", "user", "Prefer concise bullet points.")
        st = memory_manager.get_short_term("task_mem_1")
        assert len(st) == 1

        # 2. Task working memory
        memory_manager.set_working_data("task_mem_1", "active_region", "APAC")
        assert memory_manager.get_working_data("task_mem_1", "active_region") == "APAC"

        # 3. Memory Policy: Block sensitive passwords / tokens
        rejected, reason = await memory_manager.propose_long_term_memory(
            db,
            user_id="user_1",
            key="api_key",
            content="Bearer gsk_1234567890abcdef",
        )
        assert rejected is False
        assert "Policy violation" in reason

        # 4. Memory Policy: Store valid persistent preference
        stored, _ = await memory_manager.propose_long_term_memory(
            db,
            user_id="user_1",
            key="format_preference",
            content="Always summarize data findings using tables and bullet points.",
            memory_type=MemoryType.LONG_TERM_PREFERENCE,
        )
        assert stored is True

        mems = await memory_manager.get_long_term_memories(db, user_id="user_1")
        assert len(mems) >= 1
        assert any(m.key == "format_preference" for m in mems)


@pytest.mark.asyncio
async def test_critic_agent_verification():
    mock_llm = MockProvider()
    critic = CriticAgent(mock_llm)

    # Empty observations should fail verification
    res_empty = await critic.verify("Objective", [], [])
    assert res_empty.status == "FAIL"

    # Valid observations should pass verification
    observations = [{"step": 1, "tool": "web_search", "output": {"results": ["found"]}}]
    sources = [{"source_type": "web", "title": "Industry Report", "snippet": "Market trend"}]
    res_valid = await critic.verify("Objective", observations, sources)
    assert res_valid.status == "PASS"
    assert res_valid.score >= 0.90


def test_recovery_manager_classification_and_backoff():
    # Classify timeout
    c1 = RecoveryManager.classify_error("Execution timed out after 15 seconds")
    assert c1 == FaultClassification.TIMEOUT
    assert RecoveryManager.should_retry(0, c1) is True

    # Classify permission error (should not retry)
    c2 = RecoveryManager.classify_error("Action blocked: DESTRUCTIVE operations are blocked by system policy")
    assert c2 == FaultClassification.PERMISSION_DENIED
    assert RecoveryManager.should_retry(0, c2) is False

    # Check backoff calculation
    action = RecoveryManager.get_recovery_action("web_search", c1, {"max_results": 10}, 1)
    assert action["action"] == "RETRY_WITH_REDUCED_SCOPE"
    assert action["adjusted_params"]["max_results"] == 5
    assert action["backoff_seconds"] == 2.0


@pytest.mark.asyncio
async def test_flagship_multi_agent_demo():
    mock_llm = MockProvider()
    orchestrator = AgentOrchestrator(llm_provider=mock_llm)

    async with AsyncSessionLocal() as db:
        req = TaskCreateRequest(
            goal="Research the Indian AI job market, analyze the skills companies request, compare them with my resume, and create a personalized skill-gap report.",
            require_approval=False,
        )
        task = await TaskService.create_task(db, req)
        task_id = task.id

    # Execute full multi-agent flagship workflow
    await orchestrator.execute_task(task_id)

    async with AsyncSessionLocal() as db:
        final_task = await TaskService.get_task(db, task_id)
        assert final_task is not None
        assert final_task.status == TaskStatus.COMPLETED
        assert final_task.steps_total >= 3
        assert len(final_task.sources) >= 1
        assert final_task.final_response is not None
