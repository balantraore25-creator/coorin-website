from datetime import datetime

from app.schemas.base import BaseSchema


class CertificateResponse(BaseSchema):
    id: str
    user_id: str
    course_id: str
    certificate_number: str
    issued_at: datetime


# Vérification publique d'un numéro de certificat
class CertificateVerifyResponse(BaseSchema):
    valid: bool
    certificate_number: str
    course_title: str | None = None
    holder: str | None = None
    issued_at: datetime
