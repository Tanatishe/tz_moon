import pytest


@pytest.mark.asyncio
async def test_list_activities(client):
    r = await client.get("/activities")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert "id" in data[0]
    assert "name" in data[0]
    assert "parent_id" in data[0]
    assert "level" in data[0]
