import asyncio
import uuid
from datetime import datetime

import pytest

from app.service.task_service import TaskService
from app.models.task import Task


class DummyRepo:
    def __init__(self):
        self.items = {}

    async def get_by_title(self, title: str):
        for t in self.items.values():
            if t.title == title:
                return t
        return None

    async def add(self, task: Task) -> Task:
        if not task.id:
            task.id = uuid.uuid4()
        self.items[task.id] = task
        return task

    async def get_by_id(self, task_id):
        return self.items.get(task_id)

    async def get_all(self):
        return list(self.items.values())

    async def update(self, task: Task):
        self.items[task.id] = task
        return task

    async def delete(self, task: Task):
        self.items.pop(task.id, None)
        return True


class DummySession:
    pass


@pytest.mark.asyncio
async def test_task_service_crud(monkeypatch):
    service = TaskService(DummySession())
    dummy_repo = DummyRepo()
    monkeypatch.setattr(service, "repository", dummy_repo)

    # create
    created = await service.add_task("t1", "d")
    assert created.id in dummy_repo.items

    # get by title
    got = await service.get_task_by_title("t1")
    assert got.id == created.id

    # get by id
    got_by_id = await service.get_task_by_id(created.id)
    assert got_by_id.id == created.id

    # list
    all_items = await service.get_all_tasks()
    assert len(all_items) == 1

    # update
    created.description = "new"
    await service.update_task(created)
    assert dummy_repo.items[created.id].description == "new"

    # delete
    await service.delete(created)
    assert created.id not in dummy_repo.items


