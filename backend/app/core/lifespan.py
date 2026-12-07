import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.database import close_database, ensure_indexes, ping_database
from app.core.redis import close_redis, ping_redis

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Échec rapide : mieux vaut ne pas démarrer que répondre 500 à chaque requête
    await ping_database()
    await ensure_indexes()

    try:
        await ping_redis()
    except Exception:
        if settings.is_production:
            raise
        logger.warning("Redis indisponible : limitation de débit et cache désactivés")

    yield

    await close_redis()
    await close_database()
