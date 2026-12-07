from redis.asyncio import Redis

from app.core.config import settings

redis_client = Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    password=settings.REDIS_PASSWORD,  # défini dans Settings mais jamais transmis avant
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2,
    health_check_interval=30,
)


async def ping_redis() -> bool:
    return bool(await redis_client.ping())


async def close_redis() -> None:
    # aclose() : redis-py >= 5.0.1
    await redis_client.aclose()
