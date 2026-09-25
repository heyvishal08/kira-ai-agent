"""
Three-tier Memory System for KIRA:
1. Short-Term Memory: Active conversation context.
2. Task Working Memory: Ephemeral execution scratchpad per task.
3. Policy-Gated Long-Term Memory: Persistent facts and user preferences validated against a safety policy.
"""

import logging
import re
from typing import Any, Dict, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.app.models.memory import Memory
from backend.app.models.enums import MemoryType

logger = logging.getLogger("kira.memory")

# Policy blacklist for sensitive tokens or transient data
FORBIDDEN_MEMORY_PATTERNS = [
    r"api[_-]?key",
    r"bearer\s+[a-zA-Z0-9_\-\.]+",
    r"password",
    r"secret",
    r"private[_-]?key",
    r"session[_-]?token",
]


class MemoryPolicy:
    """Enforces boundaries before promoting candidate memories to permanent storage."""

    @staticmethod
    def evaluate(key: str, content: str) -> tuple[bool, Optional[str]]:
        if not key or len(key.strip()) < 2:
            return False, "Key is too short or empty."

        if not content or len(content.strip()) < 5:
            return False, "Content is too brief to represent a persistent fact or preference."

        combined = f"{key} {content}".lower()
        for pat in FORBIDDEN_MEMORY_PATTERNS:
            if re.search(pat, combined):
                return False, f"Policy violation: Content contains prohibited pattern matching '{pat}'."

        # Memory must represent persistent preferences, domain facts, or style guides
        return True, None


class MemoryManager:
    _instance: Optional["MemoryManager"] = None

    def __init__(self):
        # In-memory short-term context: {task_id: [messages]}
        self._short_term: Dict[str, List[Dict[str, str]]] = {}
        # In-memory working task state: {task_id: {key: value}}
        self._working_memory: Dict[str, Dict[str, Any]] = {}

    @classmethod
    def get_instance(cls) -> "MemoryManager":
        if cls._instance is None:
            cls._instance = MemoryManager()
        return cls._instance

    # 1. Short-term Memory Operations
    def append_short_term(self, task_id: str, role: str, content: str) -> None:
        if task_id not in self._short_term:
            self._short_term[task_id] = []
        self._short_term[task_id].append({"role": role, "content": content})

    def get_short_term(self, task_id: str) -> List[Dict[str, str]]:
        return self._short_term.get(task_id, [])

    # 2. Task Working Memory Operations
    def set_working_data(self, task_id: str, key: str, value: Any) -> None:
        if task_id not in self._working_memory:
            self._working_memory[task_id] = {}
        self._working_memory[task_id][key] = value

    def get_working_data(self, task_id: str, key: str) -> Optional[Any]:
        return self._working_memory.get(task_id, {}).get(key)

    def get_all_working_data(self, task_id: str) -> Dict[str, Any]:
        return self._working_memory.get(task_id, {})

    # 3. Policy-Gated Long-Term Memory Operations
    async def propose_long_term_memory(
        self,
        db: AsyncSession,
        user_id: str,
        key: str,
        content: str,
        memory_type: MemoryType = MemoryType.LONG_TERM_FACT,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> tuple[bool, Optional[str]]:
        """
        Passes candidate memory through MemoryPolicy before saving to PostgreSQL/SQLite.
        """
        is_allowed, reason = MemoryPolicy.evaluate(key, content)
        if not is_allowed:
            logger.info(f"Memory proposal rejected: {reason}")
            return False, reason

        # Upsert memory in database
        stmt = select(Memory).where(
            Memory.user_id == user_id,
            Memory.key == key,
            Memory.memory_type == memory_type,
        )
        result = await db.execute(stmt)
        existing = result.scalar_one_or_none()

        if existing:
            existing.content = content
            existing.access_count += 1
            if metadata:
                existing.metadata_payload = metadata
        else:
            mem = Memory(
                user_id=user_id,
                key=key,
                content=content,
                memory_type=memory_type,
                metadata_payload=metadata or {},
            )
            db.add(mem)

        await db.commit()
        logger.info(f"Stored long-term memory for user '{user_id}': {key}")
        return True, None

    async def get_long_term_memories(
        self,
        db: AsyncSession,
        user_id: str = "default_user",
    ) -> List[Memory]:
        stmt = select(Memory).where(Memory.user_id == user_id)
        result = await db.execute(stmt)
        return list(result.scalars().all())


memory_manager = MemoryManager.get_instance()
