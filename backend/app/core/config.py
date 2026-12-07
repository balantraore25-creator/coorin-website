from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/  (config.py est dans backend/app/core/)
BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    ENVIRONMENT: Literal["development", "production", "test"] = "development"
    API_PREFIX: str = "/api"
    LOG_LEVEL: str = "INFO"

    # Hôtes acceptés (en-tête Host). En production : le domaine + localhost (healthcheck)
    ALLOWED_HOSTS: list[str] = ["*"]
    # CORS : inutile quand le frontend et l'API sont servis sous le même domaine
    CORS_ORIGINS: list[str] = []

    # MongoDB
    MONGO_URI: str
    DATABASE_NAME: str
    MONGO_MAX_POOL_SIZE: int = 50
    MONGO_TIMEOUT_MS: int = 5000

    # JWT : secret long et aléatoire
    # python -c "import secrets; print(secrets.token_urlsafe(48))"
    JWT_SECRET_KEY: str = Field(..., min_length=32)
    JWT_ALGORITHM: Literal["HS256", "HS384", "HS512"] = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str | None = None

    # Cookies de session
    COOKIE_SECURE: bool | None = None  # None : activé automatiquement en production
    COOKIE_SAMESITE: Literal["lax", "strict", "none"] = "lax"
    COOKIE_DOMAIN: str | None = None

    # Limitation des tentatives de connexion (par IP)
    LOGIN_RATE_LIMIT: int = 5
    LOGIN_RATE_WINDOW_SECONDS: int = 300

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        extra="ignore",
    )

    # ------------------------------------------------------------------
    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

    @property
    def cookie_secure(self) -> bool:
        if self.COOKIE_SECURE is not None:
            return self.COOKIE_SECURE
        return self.is_production

    @property
    def cookie_settings(self) -> dict:
        """À utiliser pour set_cookie ET delete_cookie : mêmes attributs."""
        options: dict = {
            "httponly": True,
            "secure": self.cookie_secure,
            "samesite": self.COOKIE_SAMESITE,
            "path": "/",
        }
        if self.COOKIE_DOMAIN:
            options["domain"] = self.COOKIE_DOMAIN
        return options

    @property
    def refresh_cookie_path(self) -> str:
        """Le refresh token n'est envoyé qu'aux routes d'authentification."""
        return f"{self.API_PREFIX.rstrip('/')}/auth"

    # ------------------------------------------------------------------
    @model_validator(mode="after")
    def check_production(self):
        """Refuse de démarrer en production avec une configuration dangereuse."""
        if self.ENVIRONMENT != "production":
            return self

        problems = []
        if not self.cookie_secure:
            problems.append("COOKIE_SECURE doit être activé")
        if "*" in self.ALLOWED_HOSTS:
            problems.append("ALLOWED_HOSTS ne doit pas contenir '*'")
        if "*" in self.CORS_ORIGINS:
            problems.append("CORS_ORIGINS ne doit pas contenir '*'")
        if not self.REDIS_PASSWORD:
            problems.append("REDIS_PASSWORD est obligatoire")
        if problems:
            raise ValueError("Configuration de production invalide : " + " ; ".join(problems))
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


# Compatibilité avec `from app.core.config import settings`
settings = get_settings()
