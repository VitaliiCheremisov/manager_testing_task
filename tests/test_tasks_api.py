import uuid
from datetime import datetime

import pytest


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_create_task(client):
    payload = {"title": "Task A", "description": "Desc"}
    resp = await client.post("/v1/task/", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]
    assert data["status"] == "created"
    assert "id" in data


@pytest.mark.asyncio
async def test_create_task_conflict_on_duplicate_title(client):
    payload = {"title": "Duplicate", "description": "one"}
    r1 = await client.post("/v1/task/", json=payload)
    assert r1.status_code == 200
    r2 = await client.post("/v1/task/", json=payload)
    assert r2.status_code == 409


@pytest.mark.asyncio
async def test_get_task_by_id_and_list(client):
    create = await client.post("/v1/task/", json={"title": "Task B", "description": "d"})
    task = create.json()

    # get by id
    resp = await client.get(f"/v1/task/id/{task['id']}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == task["id"]

    # list
    resp_all = await client.get("/v1/task/all")
    assert resp_all.status_code == 200
    all_data = resp_all.json()
    assert any(item["id"] == task["id"] for item in all_data)


@pytest.mark.asyncio
async def test_update_task(client):
    created = await client.post("/v1/task/", json={"title": "To Update", "description": "old"})
    task = created.json()
    # capture previous updated_at
    prev_updated_at = task["updated_at"]
    update_payload = {"description": "new", "status": "in_progress"}
    resp = await client.patch(f"/v1/task/{task['id']}", json=update_payload)
    assert resp.status_code == 200
    updated = resp.json()
    assert updated["description"] == "new"
    assert updated["status"] == "in_progress"
    assert updated["updated_at"] != prev_updated_at


@pytest.mark.asyncio
async def test_delete_task(client):
    created = await client.post("/v1/task/", json={"title": "To Delete", "description": "x"})
    task = created.json()
    resp = await client.delete(f"/v1/task/{task['id']}")
    assert resp.status_code == 200
    msg = resp.json()
    assert "удалена" in msg["message"].lower()

    # ensure not found afterwards
    resp2 = await client.get(f"/v1/task/id/{task['id']}")
    assert resp2.status_code == 404


