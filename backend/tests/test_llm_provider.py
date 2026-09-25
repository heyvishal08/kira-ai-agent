"""
Unit tests for KIRA LLM Provider abstraction, Groq wrapper, and MockProvider.
"""

import pytest
from backend.app.llm.base import LLMMessage
from backend.app.llm.factory import get_llm_provider
from backend.app.llm.mock_provider import MockProvider
from backend.app.models.schemas import PlanSchema, VerificationResultSchema


@pytest.mark.asyncio
async def test_mock_provider_text_generation():
    provider = MockProvider()
    messages = [
        LLMMessage(role="system", content="You are a helpful assistant."),
        LLMMessage(role="user", content="Explain quantum computing in one sentence."),
    ]
    res = await provider.generate(messages)
    assert res.content
    assert res.model == "mock-llama-3.3-70b"


@pytest.mark.asyncio
async def test_mock_provider_plan_generation():
    provider = MockProvider()
    messages = [
        LLMMessage(role="user", content="Analyze sales.csv and detect anomalies"),
    ]
    plan: PlanSchema = await provider.structured_generate(messages, PlanSchema)
    assert isinstance(plan, PlanSchema)
    assert len(plan.steps) >= 2
    assert any(s.tool == "python_analysis" for s in plan.steps)


@pytest.mark.asyncio
async def test_mock_provider_verification():
    provider = MockProvider()
    messages = [
        LLMMessage(role="user", content="Verify that sales drop was calculated properly"),
    ]
    ver: VerificationResultSchema = await provider.structured_generate(messages, VerificationResultSchema)
    assert isinstance(ver, VerificationResultSchema)
    assert ver.status in ("PASS", "FAIL", "NEEDS_RETRY")
    assert len(ver.reasons) > 0


@pytest.mark.asyncio
async def test_llm_factory_fallback():
    provider = get_llm_provider(force_mock=True)
    assert isinstance(provider, MockProvider)
