import pytest
from httpx import ASGITransport, AsyncClient

from main import app


@pytest.mark.asyncio
async def test_401_no_api_key():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        r = await ac.get("/organizations/1")
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_401_wrong_api_key():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        headers={"X-API-Key": "wrong-key"},
    ) as ac:
        r = await ac.get("/organizations/1")
    assert r.status_code == 401
