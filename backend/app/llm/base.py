"""
LLM Provider Abstraction Layer for KIRA.
Defines base interfaces, message schemas, and provider protocols.
"""

from abc import ABC, abstractmethod
from typing import Any, AsyncGenerator, Dict, List, Optional, Type, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T", bound=BaseModel)


class LLMMessage(BaseModel):
    role: str = Field(..., description="system, user, assistant, or tool")
    content: str = Field(..., description="Message text content")
    name: Optional[str] = None


class LLMResponse(BaseModel):
    content: str
    model: str
    finish_reason: Optional[str] = "stop"
    usage: Dict[str, int] = Field(default_factory=lambda: {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    raw: Optional[Any] = None


class LLMProvider(ABC):
    """Abstract interface for all LLM providers (Groq, OpenAI, Mock)."""

    @abstractmethod
    async def generate(
        self,
        messages: List[LLMMessage],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        """Generates a text completion for the provided messages."""
        pass

    @abstractmethod
    async def structured_generate(
        self,
        messages: List[LLMMessage],
        response_model: Type[T],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> T:
        """Generates and parses a structured response adhering strictly to a Pydantic schema."""
        pass

    @abstractmethod
    async def stream(
        self,
        messages: List[LLMMessage],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> AsyncGenerator[str, None]:
        """Streams text chunks token-by-token."""
        pass
