# app/routes/users.py

from typing import Literal

from fastapi import APIRouter, Depends, status

from app.core.permissions import (
    ensure_self_or_admin,
    require_admin,
)
from app.core.security import get_current_user_payload
from app.schemas.user import (
    UserCreate,
    UserProfileUpdate,
    UserResponse,
)
from app.services.user_service import (
    create_user,
    get_user,
    get_user_by_email,
    get_user_by_username,
    update_user,
    delete_user,
    list_users,
    activate_user,
    deactivate_user,
    assign_role,
)

router = APIRouter(prefix="/users", tags=["Users"])

# Adapte à tes rôles réels
Role = Literal["student", "instructor", "admin"]


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def create(data: UserCreate):
    return await create_user(data)


@router.get(
    "/",
    response_model=list[UserResponse],
    dependencies=[Depends(require_admin)],
)
async def get_all_users():
    return await list_users()


@router.get("/email/{email}", response_model=UserResponse, dependencies=[Depends(require_admin)])
async def get_by_email(email: str):
    return await get_user_by_email(email)


@router.get("/username/{username}", response_model=UserResponse, dependencies=[Depends(require_admin)])
async def get_by_username(username: str):
    return await get_user_by_username(username)


@router.get("/{user_id}", response_model=UserResponse)
async def get_one_user(
    user_id: str,
    payload: dict = Depends(get_current_user_payload),
):
    ensure_self_or_admin(user_id, payload)
    return await get_user(user_id)


# UserProfileUpdate ne contient ni rôle, ni état, ni mot de passe :
# ces changements passent par les routes admin dédiées ou /auth/change-password.
@router.put("/{user_id}", response_model=UserResponse)
async def update(
    user_id: str,
    data: UserProfileUpdate,
    payload: dict = Depends(get_current_user_payload),
):
    ensure_self_or_admin(user_id, payload)
    return await update_user(user_id, data)


@router.delete("/{user_id}", dependencies=[Depends(require_admin)])
async def delete(user_id: str):
    return await delete_user(user_id)


@router.patch("/{user_id}/activate", dependencies=[Depends(require_admin)])
async def activate(user_id: str):
    await activate_user(user_id)
    return {"success": True, "message": "Utilisateur activé"}


@router.patch("/{user_id}/deactivate", dependencies=[Depends(require_admin)])
async def deactivate(user_id: str):
    await deactivate_user(user_id)
    return {"success": True, "message": "Utilisateur désactivé"}


@router.patch("/{user_id}/role/{role}", dependencies=[Depends(require_admin)])
async def role(user_id: str, role: Role):
    await assign_role(user_id, role)
    return {"success": True, "message": f"Rôle {role} attribué"}
