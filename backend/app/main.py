from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import settings
from app.core.errors import register_exception_handlers
from app.core.lifespan import lifespan
from app.core.logging import setup_logging
from app.core.middleware import add_middlewares
from app.routes import (
    attempts,
    auth,
    certificates,
    courses,
    enrollments,
    health,
    lessons,
    modules,
    payments,
    progress,
    questions,
    quizzes,
    users,
)

ROUTERS = [
    auth,
    users,
    courses,
    modules,
    lessons,
    quizzes,
    questions,
    attempts,
    enrollments,
    progress,
    certificates,
    payments,
    health,
]


def create_app() -> FastAPI:
    setup_logging(settings.LOG_LEVEL, json_logs=settings.is_production)
    prefix = settings.API_PREFIX.rstrip("/")

    app = FastAPI(
        title="Sira Mathlab API",
        version="1.0.0",
        lifespan=lifespan,
        # Documentation désactivée en production
        docs_url=None if settings.is_production else f"{prefix}/docs",
        redoc_url=None,
        openapi_url=None if settings.is_production else f"{prefix}/openapi.json",
    )

    # Le dernier middleware ajouté est le plus extérieur
    add_middlewares(app)

    if settings.CORS_ORIGINS:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.CORS_ORIGINS,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
            allow_headers=["Content-Type"],
        )

    app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.ALLOWED_HOSTS)

    register_exception_handlers(app)

    for module in ROUTERS:
        app.include_router(module.router, prefix=prefix)

    return app


app = create_app()
