"""
Permissions : s'appuie sur security.py (qui contient déjà require_roles,
get_current_user_id, etc.) et ajoute les vérifications de propriété.
"""

from fastapi import Cookie, HTTPException, status

from app.core.security import (
    get_current_user_id,
    get_current_user_payload,
    require_role,
    require_roles,
    verify_access_token,
)

__all__ = [
    "ensure_owner_or_admin",
    "ensure_self_or_admin",
    "get_current_user_id",
    "get_current_user_payload",
    "get_optional_user_payload",
    "require_admin",
    "require_instructor",
    "require_role",
    "require_roles",
]

require_admin = require_roles("admin")
require_instructor = require_roles("instructor", "admin")


async def get_optional_user_payload(
    access_token: str | None = Cookie(default=None),
) -> dict | None:
    """Visiteur anonyme ou session invalide : None, sans erreur (pages publiques)."""
    if not access_token:
        return None
    try:
        return await verify_access_token(access_token)
    except HTTPException:
        return None


def _is_admin(payload: dict) -> bool:
    return "admin" in payload.get("roles", []) or payload.get("role") == "admin"


def ensure_self_or_admin(user_id: str, payload: dict) -> None:
    """Un utilisateur n'agit que sur son propre compte, sauf administrateur."""
    if str(payload["sub"]) != str(user_id) and not _is_admin(payload):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé",
        )


def ensure_owner_or_admin(resource, payload: dict, field: str = "user_id") -> None:
    """
    Vérifie que `resource` (dict ou objet) appartient à l'utilisateur du token.
    Adapte `field` au nom réel du champ propriétaire dans tes documents.
    Si le champ est introuvable, l'accès est refusé (échec sécurisé).
    """
    owner = resource.get(field) if isinstance(resource, dict) else getattr(resource, field, None)

    if owner is None or (str(owner) != str(payload["sub"]) and not _is_admin(payload)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès refusé",
        )
