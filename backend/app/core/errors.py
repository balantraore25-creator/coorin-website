import logging

from bson.errors import InvalidId
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pymongo.errors import DuplicateKeyError

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        # Réponse par défaut de FastAPI = renvoie aussi `input` (donc le mot de passe saisi).
        errors = [
            {"loc": list(e.get("loc", ())), "msg": e.get("msg", ""), "type": e.get("type", "")}
            for e in exc.errors()
        ]
        return JSONResponse(status_code=422, content={"detail": errors})

    @app.exception_handler(InvalidId)
    async def invalid_id(request: Request, exc: InvalidId):
        return JSONResponse(status_code=400, content={"detail": "Invalid identifier"})

    @app.exception_handler(DuplicateKeyError)
    async def duplicate_key(request: Request, exc: DuplicateKeyError):
        return JSONResponse(status_code=409, content={"detail": "Resource already exists"})

    @app.exception_handler(Exception)
    async def unhandled(request: Request, exc: Exception):
        # Détails dans les logs, jamais dans la réponse
        logger.exception("Unhandled error")
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Internal server error",
                "request_id": getattr(request.state, "request_id", None),
            },
        )
