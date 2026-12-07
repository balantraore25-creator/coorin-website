from fastapi import APIRouter, Depends, HTTPException, status

from app.core.permissions import ensure_owner_or_admin, get_current_user_id, require_admin
from app.core.security import get_current_user_payload
from app.schemas.payment import PaymentCreate, PaymentResponse
from app.services.course_service import get_course
from app.services.payment_service import (
    confirm_payment,
    create_payment,
    get_payment,
    get_user_payments,
)

router = APIRouter(prefix="/payments", tags=["Payments"])


# Le client n'envoie que course_id et method.
# Le montant vient du prix du cours, l'utilisateur vient du token.
@router.post("/", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create(
    payload: PaymentCreate,
    user_id: str = Depends(get_current_user_id),
):
    course = await get_course(payload.course_id)  # 404 si absent ou inactif
    price = course.get("price", 0)
    if price <= 0:
        raise HTTPException(status_code=400, detail="This course is free: enroll directly")

    return await create_payment(
        payload.model_copy(update={"user_id": user_id, "amount": float(price)})
    )


@router.get("/me", response_model=list[PaymentResponse])
async def my_payments(user_id: str = Depends(get_current_user_id)):
    return await get_user_payments(user_id)


@router.get(
    "/user/{user_id}",
    response_model=list[PaymentResponse],
    dependencies=[Depends(require_admin)],
)
async def user_payments(user_id: str):
    return await get_user_payments(user_id)


# Confirmation manuelle (ou appel depuis le webhook d'un prestataire) : inscrit la personne
@router.post(
    "/{payment_id}/confirm",
    response_model=PaymentResponse,
    dependencies=[Depends(require_admin)],
)
async def confirm(payment_id: str):
    return await confirm_payment(payment_id)


@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_one(
    payment_id: str,
    payload: dict = Depends(get_current_user_payload),
):
    payment = await get_payment(payment_id)
    ensure_owner_or_admin(payment, payload)  # champ "user_id"
    return payment
