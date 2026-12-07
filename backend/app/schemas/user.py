from datetime import datetime
from enum import Enum

from pydantic import EmailStr

from app.schemas.base import BaseSchema


class UserRole(str, Enum):
    ADMIN = "admin"
    INSTRUCTOR = "instructor"
    STUDENT = "student"


class UserCreate(BaseSchema):
    username: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.STUDENT


# Réservé à l'administration (plus utilisé par PUT /users/{id})
class UserUpdate(BaseSchema):
    username: str | None = None
    email: EmailStr | None = None
    password: str | None = None

    role: UserRole | None = None

    active: bool | None = None

    is_verified: bool | None = None


# Profil modifiable par l'utilisateur lui-même : ni rôle, ni état, ni mot de passe
# (le mot de passe se change via /auth/change-password)
class UserProfileUpdate(BaseSchema):
    username: str | None = None
    email: EmailStr | None = None


class UserResponse(BaseSchema):
    id: str

    username: str

    email: EmailStr

    role: str

    roles: list[str]

    active: bool

    is_verified: bool

    created_at: datetime | None = None

    updated_at: datetime | None = None


class DeleteResponse(BaseSchema):
    success: bool = True
    message: str
