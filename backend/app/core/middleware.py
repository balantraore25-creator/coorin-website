import logging
import re
import time
from uuid import uuid4

from fastapi import FastAPI, Request

from app.core.config import settings
from app.core.logging import request_id_ctx

logger = logging.getLogger("app.access")

_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9\-]{8,64}$")


def add_middlewares(app: FastAPI) -> None:
    auth_prefix = f"{settings.API_PREFIX.rstrip('/')}/auth"

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        # On ne recopie un identifiant fourni par le client que s'il est inoffensif
        incoming = request.headers.get("x-request-id", "")
        request_id = incoming if _REQUEST_ID_RE.match(incoming) else uuid4().hex
        request.state.request_id = request_id
        token = request_id_ctx.set(request_id)
        start = time.perf_counter()
        status_code = 500

        try:
            response = await call_next(request)
            status_code = response.status_code
        finally:
            logger.info(
                "request",
                extra={
                    "method": request.method,
                    "path": request.url.path,  # sans query string ni corps : pas de données sensibles
                    "status": status_code,
                    "duration_ms": round((time.perf_counter() - start) * 1000, 1),
                    "client": request.client.host if request.client else None,
                },
            )
            request_id_ctx.reset(token)

        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        if request.url.path.startswith(auth_prefix):
            # Les réponses d'authentification ne doivent jamais être mises en cache
            response.headers["Cache-Control"] = "no-store"
        return response
