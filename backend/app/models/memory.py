"""
Memory model for KIRA short-term, working, and policy-gated long-term memory.
"""

from sqlalchemy import (
    Column,
    String,
    Text,
    Float,
    Integer,
    DateTime,
    JSON,
    Enum as SQLEnum,
    Index,
)
from backend.app.database.session import Base
from backend.app.models.enums import MemoryType
from backend.app.models.task import generate_uuid, utcnow


class Memory(Base):
    __tablename__ = "memories"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), default="default_user", index=True)
    memory_type = Column(SQLEnum(MemoryType), nullable=False, index=True)
    key = Column(String(255), nullable=False, index=True)
    content = Column(Text, nullable=False)
    metadata_payload = Column(JSON, nullable=True)
    confidence = Column(Float, default=1.0)
    access_count = Column(Integer, default=0)
    last_accessed_at = Column(DateTime(timezone=True), default=utcnow)
    created_at = Column(DateTime(timezone=True), default=utcnow, index=True)


Index("ix_memories_user_type_key", Memory.user_id, Memory.memory_type, Memory.key)
