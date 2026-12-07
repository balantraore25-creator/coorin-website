"""
Crée le premier administrateur (l'inscription publique ne crée que des étudiants).

    docker compose exec api python -m scripts.create_admin admin@exemple.com admin
Le mot de passe est demandé en saisie masquée (ou lu dans ADMIN_PASSWORD).
"""

import asyncio
import getpass
import os
import sys
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from app.core.database import close_database, ensure_indexes, users_collection
from app.core.security import hash_password
from app.schemas.auth import validate_password_strength


async def main(email: str, username: str) -> int:
    password = os.environ.get("ADMIN_PASSWORD") or getpass.getpass("Mot de passe : ")
    try:
        validate_password_strength(password)
    except ValueError as exc:
        print(f"Mot de passe refusé : {exc}")
        return 1

    await ensure_indexes()
    try:
        await users_collection.insert_one(
            {
                "username": username,
                "email": email.strip().lower(),
                "password": hash_password(password),
                "role": "admin",
                "roles": ["admin"],
                "active": True,
                "is_verified": True,
                "created_at": datetime.now(timezone.utc),
                "updated_at": None,
            }
        )
    except DuplicateKeyError:
        print("Un utilisateur avec cet e-mail ou ce nom existe déjà.")
        return 1
    finally:
        await close_database()

    print(f"Administrateur {email} créé.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage : python -m scripts.create_admin <email> <username>")
        sys.exit(2)
    sys.exit(asyncio.run(main(sys.argv[1], sys.argv[2])))
