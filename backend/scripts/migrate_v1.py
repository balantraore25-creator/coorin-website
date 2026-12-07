"""
Prépare une base existante avant d'activer les index uniques et la nouvelle authentification.

    docker compose exec api python -m scripts.migrate_v1          # simulation
    docker compose exec api python -m scripts.migrate_v1 --apply  # applique

1. e-mails en minuscules ;
2. champ is_verified ajouté s'il manque ;
3. rapport des doublons qui empêcheraient la création des index uniques.
"""

import asyncio
import sys

from app.core.database import (
    certificates_collection,
    close_database,
    enrollments_collection,
    payments_collection,
    users_collection,
)


async def duplicates(collection, fields: list[str]) -> list[dict]:
    group_id = {field: f"${field}" for field in fields}
    pipeline = [
        {"$group": {"_id": group_id, "count": {"$sum": 1}}},
        {"$match": {"count": {"$gt": 1}}},
    ]
    cursor = await collection.aggregate(pipeline)
    return await cursor.to_list(None)


async def main(apply: bool) -> int:
    mixed_case = await users_collection.count_documents(
        {"$expr": {"$ne": ["$email", {"$toLower": "$email"}]}}
    )
    missing_verified = await users_collection.count_documents({"is_verified": {"$exists": False}})
    print(f"E-mails à passer en minuscules : {mixed_case}")
    print(f"Utilisateurs sans is_verified   : {missing_verified}")

    if apply:
        if mixed_case:
            await users_collection.update_many(
                {}, [{"$set": {"email": {"$toLower": "$email"}}}]
            )
        if missing_verified:
            await users_collection.update_many(
                {"is_verified": {"$exists": False}}, {"$set": {"is_verified": False}}
            )

    problems = 0
    checks = [
        ("users.email", users_collection, ["email"]),
        ("users.username", users_collection, ["username"]),
        ("enrollments (user_id, course_id)", enrollments_collection, ["user_id", "course_id"]),
        ("certificates.certificate_number", certificates_collection, ["certificate_number"]),
        ("payments.transaction_id", payments_collection, ["transaction_id"]),
    ]
    for label, collection, fields in checks:
        dups = await duplicates(collection, fields)
        if dups:
            problems += len(dups)
            print(f"DOUBLONS dans {label} : {len(dups)} valeur(s), exemple {dups[0]['_id']}")

    await close_database()
    if problems:
        print("Corrige ces doublons avant de démarrer l'API (les index uniques échoueraient).")
        return 1
    print("Aucun doublon : les index uniques peuvent être créés." + ("" if apply else " (simulation)"))
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main("--apply" in sys.argv)))
