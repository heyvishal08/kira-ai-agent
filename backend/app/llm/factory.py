"""
LLM Provider Factory.
Instantiates the appropriate LLM provider based on settings or explicit override.
"""

from typing import Optional
from backend.app.core.config import settings
from backend.app.llm.base import LLMProvider
from backend.app.llm.groq_provider import GroqProvider
from backend.app.llm.mock_provider import MockProvider

_cached_provider: Optional[LLMProvider] = None


def get_llm_provider(
    provider_name: Optional[str] = None,
    force_mock: bool = False,
) -> LLMProvider:
    """Returns an active LLMProvider instance."""
    selected = provider_name or settings.DEFAULT_LLM_PROVIDER

    if force_mock:
        return MockProvider()

    if selected == "groq":
        # If API key is not configured or in testing mode, fallback gracefully to MockProvider
        if not settings.GROQ_API_KEY or len(settings.GROQ_API_KEY.strip()) < 10 or settings.GROQ_API_KEY.startswith("your_"):
            return MockProvider()
        return GroqProvider(api_key=settings.GROQ_API_KEY)

    elif selected == "mock":
        return MockProvider()

    # Default to Groq if key exists, otherwise Mock
    if settings.GROQ_API_KEY and not settings.GROQ_API_KEY.startswith("your_"):
        return GroqProvider()
    return MockProvider()
