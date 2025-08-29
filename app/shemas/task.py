from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from uuid import UUID


class TaskResponseSсhema(BaseModel):
    """Схема ответа при создании задачи"""
    id: UUID = Field(..., description="Уникальный идентификатор записи")
    title: str = Field(..., description="Название задачи")
    description: Optional[str] = Field(None, description="Описание задачи")
    status: str = Field(..., description="Статус задачи")
    created_at: datetime = Field(..., description="Время создание записи")
    updated_at: datetime = Field(..., description="Время обновления записи")
    
    model_config = ConfigDict(from_attributes=True)


class TaskCreateSchema(BaseModel):
    """Схема для создания новой задачи"""
    title: str = Field(..., min_length=1, max_length=255, description="Название задачи")
    description: Optional[str] = Field(None, max_length=1000, description="Описание задачи")

class TaskUpdateSchema(BaseModel):
    description: str = Field(..., max_length=1000, description="Описание задачи")
    status: Optional[str] = Field(..., description="Статус задачи")
