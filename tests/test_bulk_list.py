import pytest


@pytest.mark.asyncio
async def test_list_many_items_and_format(client):
    # create a bunch of tasks
    for i in range(15):
        await client.post("/v1/task/", json={"title": f"t-{i}", "description": f"d-{i}"})

    resp = await client.get("/v1/task/all")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 15

    sample = data[0]
    # fields presence and types
    assert set(["id", "title", "description", "status", "created_at", "updated_at"]).issubset(sample.keys())


