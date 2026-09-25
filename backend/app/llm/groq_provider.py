"""
Groq API implementation of LLMProvider.
Integrates Llama 3.3 70B Versatile and Llama 3.1 8B Instant via AsyncGroq.
"""

import json
import re
import logging
from typing import Any, AsyncGenerator, Dict, List, Optional, Type, TypeVar
from groq import AsyncGroq, APIError, RateLimitError
from pydantic import BaseModel, ValidationError

from backend.app.core.config import settings
from backend.app.llm.base import LLMProvider, LLMMessage, LLMResponse

logger = logging.getLogger("kira.llm.groq")
T = TypeVar("T", bound=BaseModel)


class GroqProvider(LLMProvider):
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.GROQ_API_KEY
        if not self.api_key:
            logger.warning("GroqProvider initialized without an API key.")
        self.client = AsyncGroq(
            api_key=self.api_key or "gsk_dummy_placeholder",
            timeout=float(settings.GROQ_TIMEOUT_SECONDS),
        )

    def _prepare_messages(self, messages: List[LLMMessage]) -> List[Dict[str, str]]:
        formatted = []
        for m in messages:
            msg = {"role": m.role, "content": m.content}
            if m.name:
                msg["name"] = m.name
            formatted.append(msg)
        return formatted

    async def generate(
        self,
        messages: List[LLMMessage],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        target_model = model or settings.GROQ_DEFAULT_MODEL
        temp = temperature if temperature is not None else settings.GROQ_TEMPERATURE
        tokens = max_tokens or settings.GROQ_MAX_TOKENS

        try:
            res = await self.client.chat.completions.create(
                model=target_model,
                messages=self._prepare_messages(messages),
                temperature=temp,
                max_tokens=tokens,
            )
            choice = res.choices[0]
            usage_dict = {
                "prompt_tokens": res.usage.prompt_tokens if res.usage else 0,
                "completion_tokens": res.usage.completion_tokens if res.usage else 0,
                "total_tokens": res.usage.total_tokens if res.usage else 0,
            }
            return LLMResponse(
                content=choice.message.content or "",
                model=res.model,
                finish_reason=choice.finish_reason or "stop",
                usage=usage_dict,
                raw=res,
            )
        except Exception as exc:
            logger.error(f"Groq generation failed: {exc}", exc_info=True)
            raise

    async def structured_generate(
        self,
        messages: List[LLMMessage],
        response_model: Type[T],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> T:
        target_model = model or settings.GROQ_DEFAULT_MODEL
        temp = temperature if temperature is not None else settings.GROQ_TEMPERATURE

        # Append JSON schema instruction
        schema_json = json.dumps(response_model.model_json_schema(), indent=2)
        system_injection = LLMMessage(
            role="system",
            content=(
                f"You MUST reply with a valid JSON object strictly matching this schema:\n"
                f"{schema_json}\n"
                f"Do not include any explanation or markdown formatting outside the JSON."
            ),
        )
        augmented_messages = [system_injection] + messages

        try:
            res = await self.client.chat.completions.create(
                model=target_model,
                messages=self._prepare_messages(augmented_messages),
                temperature=temp,
                response_format={"type": "json_object"},
            )
            raw_text = res.choices[0].message.content or "{}"
            
            # Clean markdown code block wraps if present
            cleaned = re.sub(r"^```(?:json)?\s*", "", raw_text.strip())
            cleaned = re.sub(r"\s*```$", "", cleaned)

            return response_model.model_validate_json(cleaned)
        except ValidationError as val_err:
            logger.error(f"Structured output failed schema validation: {val_err}. Raw: {raw_text}")
            raise
        except Exception as exc:
            logger.error(f"Groq structured generation error: {exc}", exc_info=True)
            raise

    async def stream(
        self,
        messages: List[LLMMessage],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> AsyncGenerator[str, None]:
        target_model = model or settings.GROQ_DEFAULT_MODEL
        temp = temperature if temperature is not None else settings.GROQ_TEMPERATURE

        stream_res = await self.client.chat.completions.create(
            model=target_model,
            messages=self._prepare_messages(messages),
            temperature=temp,
            stream=True,
        )
        async for chunk in stream_res:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
