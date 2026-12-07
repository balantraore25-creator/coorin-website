# app/schemas/auth.py

import re

from pydantic import BaseModel, EmailStr, Field, field_validator


# ===================================
# PASSWORD VALIDATOR
# ===================================

def validate_password_strength(password: str) -> str:
    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters")

    # bcrypt ignore ou refuse tout ce qui dépasse 72 octets
    if len(password.encode("utf-8")) > 72:
        raise ValueError("Password must not exceed 72 bytes")

    if not re.search(r"[A-Z]", password):
        raise ValueError("Password must contain at least one uppercase letter")

    if not re.search(r"[a-z]", password):
        raise ValueError("Password must contain at least one lowercase letter")

    if not re.search(r"\d", password):
        raise ValueError("Password must contain at least one digit")

    if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>/?]", password):
        raise ValueError("Password must contain at least one special character")

    return password


# ===================================
# REGISTER
# ===================================

class RegisterSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str
    # `role` supprimé : le client ne choisit jamais son rôle

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str):
        return validate_password_strength(value)


# ===================================
# LOGIN
# ===================================

class LoginSchema(BaseModel):
    email: EmailStr
    password: str = Field(..., max_length=128)


# ===================================
# REFRESH TOKEN
# ===================================

class RefreshTokenSchema(BaseModel):
    refresh_token: str


# ===================================
# CHANGE PASSWORD
# ===================================

class ChangePasswordSchema(BaseModel):
    old_password: str = Field(..., max_length=128)
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, value: str):
        return validate_password_strength(value)


# ===================================
# FORGOT / RESET PASSWORD (routes à écrire)
# ===================================

class ForgotPasswordSchema(BaseModel):
    email: EmailStr


class ResetPasswordSchema(BaseModel):
    token: str
    password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str):
        return validate_password_strength(value)


# ===================================
# TOKEN (usage interne : les tokens ne sortent plus dans le JSON)
# ===================================

class TokenSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"


# ===================================
# USER SESSION
# ===================================

class SessionUserSchema(BaseModel):
    id: str
    username: str
    email: EmailStr
    role: str
    roles: list[str] = []
    active: bool = True


# ===================================
# RESPONSES
# ===================================

class AuthResponseSchema(BaseModel):
    success: bool
    message: str
    user_id: str | None = None


class LoginResponseSchema(BaseModel):
    success: bool
    message: str
    user: SessionUserSchema
    # `tokens` retiré : ils voyagent uniquement dans les cookies httpOnly


class RefreshResponseSchema(BaseModel):
    success: bool
    message: str
    # access_token / refresh_token retirés pour la même raison


class LogoutResponseSchema(BaseModel):
    success: bool
    message: str


class ChangePasswordResponseSchema(BaseModel):
    success: bool
    message: str


class MeResponseSchema(BaseModel):
    success: bool
    user: SessionUserSchema


# /auth/session : 200 avec user=null pour un visiteur anonyme
class SessionResponseSchema(BaseModel):
    success: bool
    user: SessionUserSchema | None = None


class ErrorResponseSchema(BaseModel):
    detail: str
