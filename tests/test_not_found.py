import pytest


@pytest.mark.asyncio
async def test_get_task_not_found(client):
    # Valid UUID but non-existent
    resp = await client.get("/v1/task/id/11111111-1111-1111-1111-111111111111")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_update_task_not_found(client):
    payload = {"description": "x", "status": "in_progress"}
    resp = await client.patch("/v1/task/11111111-1111-1111-1111-111111111111", json=payload)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_task_not_found(client):
    resp = await client.delete("/v1/task/11111111-1111-1111-1111-111111111111")
    assert resp.status_code == 404


