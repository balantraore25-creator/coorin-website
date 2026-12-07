# app/services/auth_service.py

from datetime import datetime, timezone
from uuid import uuid4

from bson import ObjectId
from fastapi import HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.core.database import users_collection
from app.core.security import (
    DUMMY_PASSWORD_HASH,
    check_login_allowed,
    create_access_token,
    create_refresh_token,
    create_session,
    decode_token,
    delete_session,
    hash_password_async,
    record_failed_login,
    reset_failed_login,
    revoke_user_sessions,
    rotate_refresh_token,
    store_refresh_token,
    verify_password_async,
    verify_refresh_token,
)
from app.schemas.auth import (
    ChangePasswordSchema,
    LoginSchema,
    RegisterSchema,
)

# =====================================================
# HELPERS
# =====================================================


def now() -> datetime:
    return datetime.now(timezone.utc)


def normalize_email(email: str) -> str:
    return email.strip().lower()


def validate_object_id(value: str) -> ObjectId:
    if not ObjectId.is_valid(value):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid ObjectId format",
        )
    return ObjectId(value)


def serialize_user(user: dict) -> dict:
    return {
        "id": str(user["_id"]),
        "username": user["username"],
        "email": user["email"],
        "role": user.get("role", "student"),
        "roles": user.get("roles", []),
        "active": user.get("active", True),
    }


def build_claims(user: dict, session_id: str) -> dict:
    """Claims construites depuis la base : rôle et état toujours à jour."""
    role = user.get("role", "student")
    return {
        "sub": str(user["_id"]),
        "sid": session_id,
        "email": user["email"],
        "username": user["username"],
        "role": role,
        "roles": user.get("roles") or [role],
    }


# =====================================================
# REGISTER
# =====================================================

async def register_user(data: RegisterSchema) -> dict:
    email = normalize_email(data.email)

    user = {
        "username": data.username.strip(),
        "email": email,
        "password": await hash_password_async(data.password),
        # Le rôle n'est JAMAIS choisi par le client : l'administration le modifie ensuite
        "role": "student",
        "roles": ["student"],
        "active": True,
        "is_verified": False,
        "created_at": now(),
        "updated_at": None,
    }

    try:
        result = await users_collection.insert_one(user)
    except DuplicateKeyError as exc:
        # Nécessite les index uniques (voir ensure_indexes)
        key_pattern = (exc.details or {}).get("keyPattern", {})
        field = "Username" if "username" in key_pattern else "Email"
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"{field} already exists",
        )

    return {
        "success": True,
        "message": "User registered successfully",
        "user_id": str(result.inserted_id),
    }


# =====================================================
# LOGIN
# =====================================================

async def login_user(data: LoginSchema) -> dict:
    email = normalize_email(data.email)

    # Blocage après 5 échecs : vérifié AVANT de calculer le hash
    await check_login_allowed(email)

    user = await users_collection.find_one({"email": email})

    # Même coût de calcul que l'e-mail existe ou non
    password_ok = await verify_password_async(
        data.password,
        user["password"] if user else DUMMY_PASSWORD_HASH,
    )

    if not user or not password_ok:
        await record_failed_login(email)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    # Après le mot de passe : on ne révèle pas l'état d'un compte à un inconnu
    if not user.get("active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account disabled",
        )

    await reset_failed_login(email)

    session_id = str(uuid4())
    claims = build_claims(user, session_id)

    access_token = create_access_token(claims)
    refresh_token = create_refresh_token(claims)

    await create_session(str(user["_id"]), session_id)
    await store_refresh_token(session_id, refresh_token)

    return {
        "success": True,
        "message": "Login successful",
        "user": serialize_user(user),
        # Lus par la route pour poser les cookies, puis retirés par response_model
        "tokens": {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
        },
    }


# =====================================================
# REFRESH TOKEN
# =====================================================

async def refresh_user(refresh_token: str) -> dict:
    payload = await verify_refresh_token(refresh_token)

    # Le rôle et l'état viennent de la base, pas de l'ancien token
    user = await users_collection.find_one({"_id": validate_object_id(payload["sub"])})
    if not user or not user.get("active", True):
        await delete_session(payload["sid"])
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session invalide",
        )

    claims = build_claims(user, payload["sid"])
    access_token = create_access_token(claims)

    # None = une autre requête vient de faire la rotation : on ne touche pas au cookie
    new_refresh_token = await rotate_refresh_token(
        refresh_token,
        claims,
        is_previous=payload.get("_prev", False),
    )

    return {
        "success": True,
        "message": "Token refreshed",
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "Bearer",
    }


# =====================================================
# LOGOUT
# =====================================================

def _session_id_from(token: str | None) -> str | None:
    """Lit le sid même si le token est expiré (la signature reste vérifiée)."""
    if not token:
        return None
    try:
        return decode_token(token, verify_exp=False).get("sid")
    except HTTPException:
        return None


async def logout_user(
    refresh_token: str | None,
    access_token: str | None = None,
) -> dict:
    # Ne lève jamais d'erreur : sinon la route ne supprimerait pas les cookies
    # et la personne resterait connectée côté serveur.
    sid = _session_id_from(refresh_token) or _session_id_from(access_token)
    if sid:
        await delete_session(sid)

    return {"success": True, "message": "Logged out successfully"}


# =====================================================
# CHANGE PASSWORD
# =====================================================

async def change_password(
    user_id: str,
    data: ChangePasswordSchema,
    current_session_id: str | None = None,
) -> dict:
    object_id = validate_object_id(user_id)

    user = await users_collection.find_one({"_id": object_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if not await verify_password_async(data.old_password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )

    if data.new_password == data.old_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different",
        )

    await users_collection.update_one(
        {"_id": object_id},
        {
            "$set": {
                "password": await hash_password_async(data.new_password),
                "updated_at": now(),
            }
        },
    )

    # Les autres appareils (peut-être celui d'un voleur de compte) sont déconnectés
    await revoke_user_sessions(user_id, except_sid=current_session_id)

    return {"success": True, "message": "Password changed successfully"}


# =====================================================
# CURRENT USER
# =====================================================

async def get_current_user_info(user_id: str) -> dict:
    user = await users_collection.find_one({"_id": validate_object_id(user_id)})

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if not user.get("active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account disabled",
        )

    return serialize_user(user)
