import asyncio
import os
import sys
from pathlib import Path
import uuid
from datetime import datetime
from typing import List, Optional

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
import pytest_asyncio

PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.main import app as fastapi_app
from app.models.task import Task
from app.shemas.task import TaskCreateSchema, TaskUpdateSchema


class InMemoryTaskStore:
    def __init__(self):
        self._tasks = {}

    def clear(self):
        self._tasks.clear()

    def add(self, task: Task) -> Task:
        self._tasks[task.id] = task
        return task

    def get(self, task_id) -> Optional[Task]:
        return self._tasks.get(task_id)

    def get_by_title(self, title: str) -> Optional[Task]:
        for task in self._tasks.values():
            if task.title == title:
                return task
        return None

    def all(self) -> List[Task]:
        return list(self._tasks.values())

    def delete(self, task_id) -> bool:
        return self._tasks.pop(task_id, None) is not None


class FakeTaskService:
    def __init__(self, store: InMemoryTaskStore):
        self.store = store

    async def get_task_by_title(self, title: str) -> Optional[Task]:
        return self.store.get_by_title(title)

    async def add_task(self, title: str, description: str = None) -> Task:
        now = datetime.now()
        task = Task(
            id=uuid.uuid4(),
            title=title,
            description=description,
            status="created",
            created_at=now,
            updated_at=now,
        )
        return self.store.add(task)

    async def get_task_by_id(self, task_id) -> Optional[Task]:
        return self.store.get(task_id)

    async def get_all_tasks(self) -> List[Task]:
        return self.store.all()

    async def update_task(self, task: Task) -> Task:
        # updated_at should already be set by controller
        self.store.add(task)
        return task

    async def delete(self, task: Task):
        self.store.delete(task.id)
        return True


@pytest.fixture()
def store() -> InMemoryTaskStore:
    return InMemoryTaskStore()


@pytest.fixture()
def app(store: InMemoryTaskStore) -> FastAPI:
    # Override dependency to inject FakeTaskService
    from app.controller.task_controller import get_task_service
    from fastapi.testclient import TestClient  # noqa: F401  # ensure fastapi.testclient is importable

    def _override():
        return FakeTaskService(store)

    fastapi_app.dependency_overrides[get_task_service] = _override
    return fastapi_app


@pytest_asyncio.fixture()
async def client(app: FastAPI):
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


