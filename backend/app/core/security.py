# app/core/security.py

import hashlib
import hmac
from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import uuid4

from fastapi import Cookie, Depends, HTTPException, status
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.redis import redis_client


# =====================================================
# PASSWORD HASHING
# =====================================================

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Hash factice : permet de dépenser le même temps de calcul quand l'e-mail
# n'existe pas (évite de deviner quels e-mails sont inscrits par le temps de réponse)
DUMMY_PASSWORD_HASH = pwd_context.hash("mot-de-passe-factice-pour-le-timing")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except ValueError:
        # bcrypt refuse les mots de passe de plus de 72 octets
        return False


# bcrypt est lent par conception (~100-300 ms) : on le sort de la boucle asyncio,
# sinon toutes les autres requêtes attendent pendant le calcul.
async def hash_password_async(password: str) -> str:
    return await run_in_threadpool(hash_password, password)


async def verify_password_async(plain_password: str, hashed_password: str) -> bool:
    return await run_in_threadpool(verify_password, plain_password, hashed_password)


# =====================================================
# ROLE HIERARCHY
# =====================================================

ROLE_LEVELS = {
    "student": 1,
    "instructor": 2,
    "teacher": 2,  # ancien nom, conservé pour les données existantes
    "admin": 3,
}

# =====================================================
# TOKENS
# =====================================================

def _expiry(expires_delta: Optional[timedelta], default: timedelta) -> datetime:
    return datetime.now(timezone.utc) + (expires_delta or default)


def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None,
) -> str:
    payload = data.copy()
    payload.update(
        {
            "exp": _expiry(
                expires_delta,
                timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
            ),
            "type": "access",
            "jti": str(uuid4()),
        }
    )
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(
    data: dict,
    expires_delta: Optional[timedelta] = None,
) -> str:
    payload = data.copy()
    payload.update(
        {
            "exp": _expiry(
                expires_delta,
                timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            ),
            "type": "refresh",
            # Sans jti, deux tokens émis dans la même seconde sont identiques
            "jti": str(uuid4()),
        }
    )
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str, verify_exp: bool = True) -> dict:
    try:
        return jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={"verify_exp": verify_exp},
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide",
        )


def _digest(token: str) -> str:
    """Redis ne stocke que l'empreinte du refresh token, jamais le token lui-même."""
    return hashlib.sha256(token.encode()).hexdigest()


# =====================================================
# SESSIONS (Redis)
#   session:{sid}            -> user_id   (durée de vie absolue)
#   user_sessions:{user_id}  -> ensemble des sid de l'utilisateur
#   refresh:{sid}            -> empreinte du refresh token courant
#   refresh_prev:{sid}       -> empreinte du précédent (fenêtre de grâce)
# =====================================================

SESSION_TTL = settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400
REFRESH_GRACE_SECONDS = 20


async def create_session(user_id: str, session_id: str) -> None:
    async with redis_client.pipeline(transaction=True) as pipe:
        pipe.set(f"session:{session_id}", user_id, ex=SESSION_TTL)
        pipe.sadd(f"user_sessions:{user_id}", session_id)
        pipe.expire(f"user_sessions:{user_id}", SESSION_TTL)
        await pipe.execute()


async def store_refresh_token(session_id: str, refresh_token: str) -> None:
    await redis_client.set(
        f"refresh:{session_id}", _digest(refresh_token), ex=SESSION_TTL
    )


async def delete_session(session_id: str) -> None:
    user_id = await redis_client.get(f"session:{session_id}")
    async with redis_client.pipeline(transaction=True) as pipe:
        pipe.delete(
            f"session:{session_id}",
            f"refresh:{session_id}",
            f"refresh_prev:{session_id}",
        )
        if user_id:
            pipe.srem(f"user_sessions:{user_id}", session_id)
        await pipe.execute()


async def revoke_user_sessions(user_id: str, except_sid: str | None = None) -> None:
    """
    Déconnecte un utilisateur partout. À appeler après : changement de mot de passe,
    changement de rôle, désactivation du compte.
    """
    for sid in await redis_client.smembers(f"user_sessions:{user_id}"):
        if sid != except_sid:
            await delete_session(sid)


# =====================================================
# TOKEN VERIFICATION
# =====================================================

async def verify_access_token(token: str) -> dict:
    payload = decode_token(token)

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token invalide",
        )

    sid = payload.get("sid")
    if not sid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session invalide",
        )

    if not await redis_client.exists(f"session:{sid}"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expirée",
        )

    jti = payload.get("jti")
    if jti and await redis_client.exists(f"blacklist:{jti}"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token révoqué",
        )

    return payload


async def verify_refresh_token(token: str) -> dict:
    """
    Accepte le refresh token courant, ou le précédent pendant REFRESH_GRACE_SECONDS
    (deux onglets qui rafraîchissent en même temps). Le payload renvoyé contient
    `_prev=True` dans ce second cas.
    Tout autre token de la session = réutilisation : la session est révoquée.
    """
    payload = decode_token(token)

    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token invalide",
        )

    sid = payload.get("sid")
    if not sid or not await redis_client.exists(f"session:{sid}"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expirée",
        )

    digest = _digest(token)
    current = await redis_client.get(f"refresh:{sid}")
    previous = await redis_client.get(f"refresh_prev:{sid}")

    if current and hmac.compare_digest(current, digest):
        payload["_prev"] = False
        return payload

    if previous and hmac.compare_digest(previous, digest):
        payload["_prev"] = True
        return payload

    # Token ancien rejoué hors fenêtre de grâce : possible vol, on coupe la session
    await delete_session(sid)
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Refresh token révoqué",
    )


# Compare-and-swap atomique : un seul appel concurrent réussit la rotation
_ROTATE_SCRIPT = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
  redis.call('SET', KEYS[2], ARGV[1], 'EX', ARGV[3])
  redis.call('SET', KEYS[1], ARGV[2], 'EX', ARGV[4])
  return 1
end
return 0
"""


async def rotate_refresh_token(
    refresh_token: str,
    claims: dict,
    *,
    is_previous: bool = False,
) -> str | None:
    """
    Renvoie le nouveau refresh token, ou None si une autre requête vient de faire
    la rotation (le navigateur a déjà reçu le nouveau cookie : on n'y touche pas).
    `claims` ne doit contenir ni exp, ni type, ni jti.
    """
    if is_previous:
        return None

    sid = claims["sid"]
    ttl = await redis_client.ttl(f"session:{sid}")
    if ttl <= 0:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expirée",
        )

    # Durée de vie absolue : le nouveau token n'allonge pas la session
    new_token = create_refresh_token(claims, expires_delta=timedelta(seconds=ttl))

    swapped = await redis_client.eval(
        _ROTATE_SCRIPT,
        2,
        f"refresh:{sid}",
        f"refresh_prev:{sid}",
        _digest(refresh_token),
        _digest(new_token),
        REFRESH_GRACE_SECONDS,
        ttl,
    )
    return new_token if swapped == 1 else None


# =====================================================
# COOKIE ACCESS TOKEN
# =====================================================

async def get_access_token_cookie(
    access_token: str | None = Cookie(default=None),
) -> str:
    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Non authentifié",
        )
    return access_token


async def get_current_user_payload(
    token: str = Depends(get_access_token_cookie),
):
    return await verify_access_token(token)


async def get_current_user_id(
    payload: dict = Depends(get_current_user_payload),
) -> str:
    return payload["sub"]


# =====================================================
# ROLE CHECKS
# =====================================================

def require_role(role: str):
    async def checker(payload: dict = Depends(get_current_user_payload)):
        if role not in payload.get("roles", []):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Accès refusé",
            )
        return payload

    return checker


def require_roles(*required_roles):
    async def checker(payload: dict = Depends(get_current_user_payload)):
        user_roles = payload.get("roles", [])
        if not any(role in user_roles for role in required_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permissions insuffisantes",
            )
        return payload

    return checker


def require_min_role(minimum_role: str):
    async def checker(payload: dict = Depends(get_current_user_payload)):
        user_level = ROLE_LEVELS.get(payload.get("role", "student"), 0)
        # Rôle demandé inconnu : on refuse plutôt que de planter en 500
        if user_level < ROLE_LEVELS.get(minimum_role, 99):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Accès refusé",
            )
        return payload

    return checker


# =====================================================
# FAILED LOGIN MANAGEMENT
# =====================================================

FAILED_LOGIN_LIMIT = 5
FAILED_LOGIN_WINDOW = 900  # 15 minutes


async def record_failed_login(identifier: str) -> None:
    key = f"failed_login:{identifier}"
    # SET NX EX + INCR atomiques : la clé a toujours une expiration
    async with redis_client.pipeline(transaction=True) as pipe:
        pipe.set(key, 0, ex=FAILED_LOGIN_WINDOW, nx=True)
        pipe.incr(key)
        await pipe.execute()


async def reset_failed_login(identifier: str) -> None:
    await redis_client.delete(f"failed_login:{identifier}")


async def get_failed_login_count(identifier: str) -> int:
    count = await redis_client.get(f"failed_login:{identifier}")
    return int(count or 0)


async def check_login_allowed(identifier: str) -> bool:
    if await get_failed_login_count(identifier) >= FAILED_LOGIN_LIMIT:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Compte temporairement bloqué pendant 15 minutes.",
        )
    return True


# =====================================================
# TOKEN BLACKLIST
# =====================================================

async def blacklist_access_token(payload: dict) -> None:
    jti = payload.get("jti")
    if not jti:
        return
    await redis_client.set(
        f"blacklist:{jti}",
        "revoked",
        ex=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


# =====================================================
# COOKIE SETTINGS
# =====================================================

COOKIE_SETTINGS = settings.cookie_settings
REFRESH_COOKIE_PATH = settings.refresh_cookie_path
