from datetime import datetime

from app.schemas.base import BaseSchema


class PaymentCreate(BaseSchema):
    course_id: str
    method: str
    # Renseignés par le serveur (token et prix du cours) : jamais envoyés par le client
    user_id: str | None = None
    amount: float | None = None


class PaymentResponse(BaseSchema):
    id: str
    course_id: str | None = None
    amount: float
    method: str
    status: str
    transaction_id: str
    paid_at: datetime | None = None
