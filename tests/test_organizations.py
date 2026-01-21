import pytest


@pytest.mark.asyncio
async def test_list_by_building(client):
    r = await client.get("/organizations/building/1")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert "id" in data[0] and "name" in data[0]


@pytest.mark.asyncio
async def test_list_by_activity(client):
    r = await client.get("/organizations/activity/2")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_search_by_activity_tree(client):
    r = await client.get("/organizations/search/activity?activity_id=1")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    if data:
        assert "building" in data[0]
        assert "activities" in data[0]


@pytest.mark.asyncio
async def test_search_by_name(client):
    r = await client.get("/organizations/search/name?q=ООО")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_nearby_radius(client):
    r = await client.get("/organizations/nearby?latitude=55.75&longitude=37.61&radius_km=5")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_nearby_rectangle(client):
    r = await client.get(
        "/organizations/nearby?latitude=55.76&longitude=37.60"
        "&min_lat=55.74&max_lat=55.77&min_lon=37.59&max_lon=37.62"
    )
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_nearby_400(client):
    r = await client.get("/organizations/nearby?latitude=55.75&longitude=37.61")
    assert r.status_code == 400


@pytest.mark.asyncio
async def test_get_organization(client):
    r = await client.get("/organizations/1")
    assert r.status_code == 200
    data = r.json()
    assert data["id"] == 1
    assert "name" in data
    assert "phones" in data
    assert "building" in data
    assert "activities" in data


@pytest.mark.asyncio
async def test_get_organization_404(client):
    r = await client.get("/organizations/99999")
    assert r.status_code == 404
