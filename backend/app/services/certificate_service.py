import secrets

from fastapi import HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.core.database import certificates_collection, courses_collection, users_collection
from app.services.common import not_found, now, oid, serialize, to_list


def _new_number() -> str:
    return f"SM-{now().year}-{secrets.token_hex(4).upper()}"


async def issue_certificate(user_id: str, course_id: str) -> dict:
    """Idempotent : une seule attestation par (utilisateur, cours)."""
    existing = await certificates_collection.find_one({"user_id": user_id, "course_id": course_id})
    if existing:
        return serialize(existing)

    for _ in range(5):
        doc = {
            "user_id": user_id,
            "course_id": course_id,
            "certificate_number": _new_number(),
            "issued_at": now(),
        }
        try:
            result = await certificates_collection.insert_one(doc)
        except DuplicateKeyError:
            # Numéro déjà pris, ou attestation créée entre-temps par une autre requête
            existing = await certificates_collection.find_one(
                {"user_id": user_id, "course_id": course_id}
            )
            if existing:
                return serialize(existing)
            continue
        doc["_id"] = result.inserted_id
        return serialize(doc)

    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Could not generate a certificate number",
    )


async def get_certificate(certificate_id: str) -> dict:
    certificate = await certificates_collection.find_one(
        {"_id": oid(certificate_id, "certificate id")}
    )
    if not certificate:
        raise not_found("Certificate")
    return serialize(certificate)


async def list_user_certificates(user_id: str) -> list[dict]:
    cursor = certificates_collection.find({"user_id": user_id}).sort("issued_at", -1)
    return [serialize(c) for c in await to_list(cursor)]


async def verify_certificate(number: str) -> dict:
    """Vérification publique : n'expose que le strict nécessaire."""
    certificate = await certificates_collection.find_one(
        {"certificate_number": number.strip().upper()}
    )
    if not certificate:
        raise not_found("Certificate")

    course = await courses_collection.find_one({"_id": oid(certificate["course_id"])})
    user = await users_collection.find_one({"_id": oid(certificate["user_id"])})
    return {
        "valid": True,
        "certificate_number": certificate["certificate_number"],
        "course_title": course["title"] if course else None,
        "holder": user["username"] if user else None,
        "issued_at": certificate["issued_at"],
    }
