import pytest


@pytest.mark.asyncio
async def test_openapi_contains_task_schemas(client):
    resp = await client.get("/openapi.json")
    assert resp.status_code == 200
    spec = resp.json()
    # endpoints exist
    paths = spec.get("paths", {})
    assert "/v1/task/" in paths and "post" in paths["/v1/task/"]
    assert "/v1/task/all" in paths and "get" in paths["/v1/task/all"]
    # schema reference present
    components = spec.get("components", {})
    schemas = components.get("schemas", {})
    # Pydantic v2 name mangling keeps class name
    # Ensure at least one of expected schemas exists
    expected = {"TaskResponseSсhema", "TaskCreateSchema", "TaskUpdateSchema"}
    assert expected & set(schemas.keys())


