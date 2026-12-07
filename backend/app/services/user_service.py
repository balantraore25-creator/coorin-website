from fastapi import HTTPException, status

from app.core.database import users_collection
from app.core.security import hash_password_async, revoke_user_sessions
from app.schemas.user import UserCreate, UserProfileUpdate
from app.services.common import not_found, now, oid, serialize, to_list

VALID_ROLES = {"student", "instructor", "admin"}


def _public(user: dict) -> dict:
    """Réponse utilisateur ; complète les champs absents des anciens documents."""
    out = serialize(user)
    out.setdefault("is_verified", False)
    out.setdefault("active", True)
    out.setdefault("roles", [out.get("role", "student")])
    return out


async def _get_doc(user_id: str) -> dict:
    user = await users_collection.find_one({"_id": oid(user_id, "user id")})
    if not user:
        raise not_found("User")
    return user


async def _ensure_not_last_admin(user: dict) -> None:
    """Empêche de supprimer, rétrograder ou désactiver le dernier administrateur actif."""
    if user.get("role") != "admin" or not user.get("active", True):
        return
    others = await users_collection.count_documents(
        {"role": "admin", "active": {"$ne": False}, "_id": {"$ne": user["_id"]}}
    )
    if others == 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot remove the last active administrator",
        )


async def create_user(data: UserCreate) -> dict:
    role = data.role.value
    doc = {
        "username": data.username.strip(),
        "email": data.email.strip().lower(),
        "password": await hash_password_async(data.password),
        "role": role,
        "roles": [role],
        "active": True,
        "is_verified": False,
        "created_at": now(),
        "updated_at": None,
    }
    result = await users_collection.insert_one(doc)  # doublon -> 409 (gestionnaire global)
    doc["_id"] = result.inserted_id
    return _public(doc)


async def get_user(user_id: str) -> dict:
    return _public(await _get_doc(user_id))


async def get_user_by_email(email: str) -> dict:
    user = await users_collection.find_one({"email": email.strip().lower()})
    if not user:
        raise not_found("User")
    return _public(user)


async def get_user_by_username(username: str) -> dict:
    user = await users_collection.find_one({"username": username.strip()})
    if not user:
        raise not_found("User")
    return _public(user)


async def list_users() -> list[dict]:
    users = await to_list(users_collection.find({}).sort("created_at", -1))
    return [_public(u) for u in users]


async def update_user(user_id: str, data: UserProfileUpdate) -> dict:
    user = await _get_doc(user_id)
    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    if "email" in changes:
        changes["email"] = changes["email"].strip().lower()
    if "username" in changes:
        changes["username"] = changes["username"].strip()
    if not changes:
        return _public(user)

    changes["updated_at"] = now()
    await users_collection.update_one({"_id": user["_id"]}, {"$set": changes})
    return _public(await _get_doc(user_id))


async def delete_user(user_id: str) -> dict:
    user = await _get_doc(user_id)
    await _ensure_not_last_admin(user)
    await revoke_user_sessions(user_id)
    await users_collection.delete_one({"_id": user["_id"]})
    return {"success": True, "message": "User deleted"}


async def activate_user(user_id: str) -> None:
    user = await _get_doc(user_id)
    await users_collection.update_one(
        {"_id": user["_id"]}, {"$set": {"active": True, "updated_at": now()}}
    )


async def deactivate_user(user_id: str) -> None:
    user = await _get_doc(user_id)
    await _ensure_not_last_admin(user)
    await users_collection.update_one(
        {"_id": user["_id"]}, {"$set": {"active": False, "updated_at": now()}}
    )
    await revoke_user_sessions(user_id)  # les sessions en cours sont coupées


async def assign_role(user_id: str, role: str) -> None:
    if role not in VALID_ROLES:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid role")
    user = await _get_doc(user_id)
    if role != "admin":
        await _ensure_not_last_admin(user)
    await users_collection.update_one(
        {"_id": user["_id"]},
        {"$set": {"role": role, "roles": [role], "updated_at": now()}},
    )
    await revoke_user_sessions(user_id)  # le nouveau rôle s'applique à la prochaine connexion
