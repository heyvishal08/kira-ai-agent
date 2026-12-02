"""
Tests for the Critic Agent: deterministic grounding checks that run with or without an LLM.
"""

import pytest

from backend.app.agents.critic import CriticAgent, find_ungrounded_numbers

OBSERVATIONS = [
    {
        "step": 1,
        "tool": "python_analysis",
        "output": {"total_revenue": 4521000.0, "regional_change_pct": {"Region A": -60.6, "Region B": 1.0}},
    }
]
SOURCES = [{"source_type": "python", "title": "Regional change", "snippet": "Largest revenue drop in Region A: -60.6%."}]


def test_grounded_numbers_pass():
    claims = "Region A revenue fell 60.6% in Q3. Total revenue was $4.52M."
    assert find_ungrounded_numbers(claims, str(OBSERVATIONS)) == []


def test_invented_numbers_are_flagged():
    claims = "Region A revenue fell 72.3%, costing $9,000,000."
    missing = find_ungrounded_numbers(claims, str(OBSERVATIONS))
    assert "72.3" in missing
    assert "9,000,000" in missing


@pytest.mark.asyncio
async def test_critic_flags_ungrounded_draft_without_llm():
    critic = CriticAgent(llm_provider=None)
    draft = {"answer": "Revenue in Region A dropped 72.3%.", "key_findings": []}
    result = await critic.verify("Why did revenue drop?", OBSERVATIONS, SOURCES, draft)
    assert result.status == "NEEDS_RETRY"
    assert result.score <= 0.7
    assert any("72.3" in m for m in result.missing_sources)


@pytest.mark.asyncio
async def test_critic_passes_grounded_draft_without_llm():
    critic = CriticAgent(llm_provider=None)
    draft = {"answer": "Revenue in Region A dropped 60.6% quarter over quarter.", "key_findings": []}
    result = await critic.verify("Why did revenue drop?", OBSERVATIONS, SOURCES, draft)
    assert result.status == "PASS"
    assert result.score == 1.0
    assert any("rule-based" in r for r in result.reasons)


@pytest.mark.asyncio
async def test_critic_fails_when_every_step_failed():
    critic = CriticAgent(llm_provider=None)
    obs = [{"step": 1, "tool": "web_search", "output": {"status": "failed", "error": "no results"}}]
    result = await critic.verify("Research X", obs, [], {"answer": "X is growing.", "key_findings": []})
    assert result.status == "FAIL"
    assert result.score <= 0.3
