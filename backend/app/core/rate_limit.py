import logging

from fastapi import HTTPException, Request, status
from redis.exceptions import RedisError

from app.core.redis import redis_client

logger = logging.getLogger(__name__)


def rate_limit(name: str, limit: int, window_seconds: int):
    """
    Dépendance FastAPI : au plus `limit` appels par `window_seconds` et par IP.

    Derrière un reverse proxy, lance uvicorn avec --proxy-headers et
    --forwarded-allow-ips, sinon toutes les personnes partagent l'IP du proxy.
    """

    async def dependency(request: Request) -> None:
        ip = request.client.host if request.client else "inconnue"
        key = f"rl:{name}:{ip}"

        try:
            # SET NX EX + INCR dans une transaction : la clé a toujours une expiration
            async with redis_client.pipeline(transaction=True) as pipe:
                pipe.set(key, 0, ex=window_seconds, nx=True)
                pipe.incr(key)
                _, count = await pipe.execute()
            if count > limit:
                retry_after = max(await redis_client.ttl(key), 1)
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Trop de tentatives. Réessaie plus tard.",
                    headers={"Retry-After": str(retry_after)},
                )
        except RedisError:
            # Redis indisponible : on laisse passer plutôt que de bloquer la connexion
            logger.warning("Limitation de débit ignorée : Redis indisponible")

    return dependency
