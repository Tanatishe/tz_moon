import os
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

TEST_DB = Path(__file__).resolve().parent.parent / "test_tz_moon.db"
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{TEST_DB}"
os.environ["API_KEY"] = "test-key"

from main import app

from app.db import seed


@pytest.fixture(scope="session", autouse=True)
async def init_db():
    if TEST_DB.exists():
        TEST_DB.unlink(missing_ok=True)
    await seed.seed()


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        headers={"X-API-Key": "test-key"},
    ) as ac:
        yield ac
