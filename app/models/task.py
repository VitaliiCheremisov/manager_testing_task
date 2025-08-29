from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
import enum

from ..database import Base


class TaskStatus(str, enum.Enum):
    """Статусы задач"""
    CREATED = "created"      # Создано
    IN_PROGRESS = "in_progress"  # В работе
    COMPLETED = "completed"  # Завершено


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = {"schema": "manager"}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    # Store status as plain string to match current DB schema
    status = Column(String(20), nullable=False, default=TaskStatus.CREATED.value, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now())
