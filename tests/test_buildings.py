import pytest


@pytest.mark.asyncio
async def test_list_buildings(client):
    r = await client.get("/buildings")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert "id" in data[0]
    assert "address" in data[0]
    assert "latitude" in data[0]
    assert "longitude" in data[0]


@pytest.mark.asyncio
async def test_list_buildings_filter(client):
    r = await client.get(
        "/buildings?latitude=55.75&longitude=37.61&radius_km=2"
    )
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
