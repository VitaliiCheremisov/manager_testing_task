import pytest


class ExplodingService:
    async def get_task_by_title(self, title: str):
        raise RuntimeError("boom")

    async def add_task(self, *args, **kwargs):
        raise RuntimeError("boom")

    async def get_task_by_id(self, *args, **kwargs):
        raise RuntimeError("boom")

    async def get_all_tasks(self, *args, **kwargs):
        raise RuntimeError("boom")

    async def update_task(self, *args, **kwargs):
        raise RuntimeError("boom")

    async def delete(self, *args, **kwargs):
        raise RuntimeError("boom")


@pytest.mark.asyncio
async def test_create_task_internal_error(app, client):
    from app.controller.task_controller import get_task_service

    def _override():
        return ExplodingService()

    app.dependency_overrides[get_task_service] = _override

    resp = await client.post("/v1/task/", json={"title": "x", "description": "y"})
    assert resp.status_code == 500


@pytest.mark.asyncio
async def test_get_all_internal_error(app, client):
    from app.controller.task_controller import get_task_service

    def _override():
        return ExplodingService()

    app.dependency_overrides[get_task_service] = _override

    resp = await client.get("/v1/task/all")
    assert resp.status_code == 500


