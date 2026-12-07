"""
Tests d'intégration : ils utilisent de vrais MongoDB et Redis
(en local : docker compose -f docker-compose.dev.yml up -d mongo redis).
Les réglages de test sont posés AVANT d'importer l'application.
"""

import os

os.environ["ENVIRONMENT"] = "test"
os.environ.setdefault("MONGO_URI", "mongodb://localhost:27017")
os.environ["DATABASE_NAME"] = "sira_mathlab_test"
os.environ["JWT_SECRET_KEY"] = "t" * 48
os.environ.setdefault("REDIS_HOST", "localhost")
os.environ["REDIS_DB"] = "15"

import pytest  # noqa: E402
import pytest_asyncio  # noqa: E402
from asgi_lifespan import LifespanManager  # noqa: E402
from httpx import ASGITransport, AsyncClient  # noqa: E402

from app.core.database import db  # noqa: E402
from app.core.redis import redis_client  # noqa: E402
from app.main import app  # noqa: E402
from tests.helpers import VALID_USER  # noqa: E402

async def _clean() -> None:
    for name in await db.list_collection_names():
        await db[name].delete_many({})
    await redis_client.flushdb()


@pytest_asyncio.fixture(scope="session", loop_scope="session", autouse=True)
async def lifespan():
    # La fermeture des connexions se fait à la fin de la session de tests
    async with LifespanManager(app):
        yield


@pytest_asyncio.fixture(autouse=True)
async def clean_state(lifespan):
    await _clean()
    yield


@pytest_asyncio.fixture
async def client(lifespan):
    # Un client par test = un jar de cookies vierge
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


@pytest.fixture
def valid_user() -> dict:
    return dict(VALID_USER)
