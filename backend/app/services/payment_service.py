"""
Paiements. Sans prestataire en ligne, un paiement reste « pending » jusqu'à sa confirmation
par un administrateur (POST /payments/{id}/confirm), qui inscrit alors la personne au cours.
Pour brancher un prestataire, appelle confirm_payment() depuis son webhook (signature vérifiée).
"""

from uuid import uuid4

from fastapi import HTTPException, status

from app.core.database import payments_collection
from app.schemas.payment import PaymentCreate
from app.services.common import not_found, now, oid, serialize, to_list
from app.services.enrollment_service import enroll_user


async def create_payment(data: PaymentCreate) -> dict:
    # user_id et amount sont imposés par la route (token et prix du cours)
    if not data.user_id or data.amount is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="user_id and amount are required"
        )
    method = data.method.strip()
    if not method:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="method is required"
        )

    previous = await payments_collection.find_one(
        {"user_id": data.user_id, "course_id": data.course_id, "status": {"$in": ["pending", "paid"]}}
    )
    if previous:
        if previous["status"] == "paid":
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Course already paid")
        return serialize(previous)  # idempotent : un paiement en attente existe déjà

    doc = {
        "user_id": data.user_id,
        "course_id": data.course_id,
        "amount": float(data.amount),
        "method": method,
        "status": "pending",
        "transaction_id": uuid4().hex,
        "created_at": now(),
        "paid_at": None,
    }
    result = await payments_collection.insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize(doc)


async def get_payment(payment_id: str) -> dict:
    payment = await payments_collection.find_one({"_id": oid(payment_id, "payment id")})
    if not payment:
        raise not_found("Payment")
    return serialize(payment)


async def get_user_payments(user_id: str) -> list[dict]:
    cursor = payments_collection.find({"user_id": user_id}).sort("created_at", -1)
    return [serialize(p) for p in await to_list(cursor)]


async def confirm_payment(payment_id: str) -> dict:
    payment = await payments_collection.find_one({"_id": oid(payment_id, "payment id")})
    if not payment:
        raise not_found("Payment")
    if payment["status"] == "paid":
        return serialize(payment)  # idempotent
    if payment["status"] != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=f"Payment is {payment['status']}"
        )

    await payments_collection.update_one(
        {"_id": payment["_id"]}, {"$set": {"status": "paid", "paid_at": now()}}
    )

    try:
        await enroll_user(payment["user_id"], payment["course_id"], skip_payment_check=True)
    except HTTPException as exc:
        if exc.status_code != status.HTTP_409_CONFLICT:  # déjà inscrit : rien à faire
            raise

    return serialize(await payments_collection.find_one({"_id": payment["_id"]}))
