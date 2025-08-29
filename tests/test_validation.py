import pytest


@pytest.mark.asyncio
async def test_create_task_validation_empty_title(client):
    resp = await client.post("/v1/task/", json={"title": "", "description": "x"})
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_create_task_validation_title_too_long(client):
    long_title = "a" * 256
    resp = await client.post("/v1/task/", json={"title": long_title, "description": "x"})
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_create_task_validation_description_too_long(client):
    long_desc = "a" * 1001
    resp = await client.post("/v1/task/", json={"title": "ok", "description": long_desc})
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_update_task_requires_fields(client):
    # create
    created = await client.post("/v1/task/", json={"title": "upd-req", "description": "x"})
    task = created.json()
    # missing both required fields -> 422
    resp = await client.patch(f"/v1/task/{task['id']}", json={})
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_get_task_invalid_uuid_returns_422(client):
    resp = await client.get("/v1/task/id/not-a-uuid")
    assert resp.status_code == 422


