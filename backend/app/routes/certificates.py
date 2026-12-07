from fastapi import APIRouter, Depends

from app.core.permissions import ensure_owner_or_admin, get_current_user_id, require_admin
from app.core.security import get_current_user_payload
from app.schemas.certificate import CertificateResponse, CertificateVerifyResponse
from app.services.certificate_service import (
    get_certificate,
    list_user_certificates,
    verify_certificate,
)

router = APIRouter(prefix="/certificates", tags=["Certificates"])


@router.get("/me", response_model=list[CertificateResponse])
async def my_certificates(user_id: str = Depends(get_current_user_id)):
    return await list_user_certificates(user_id)


# Vérification publique : un employeur peut contrôler un numéro de certificat
@router.get("/verify/{number}", response_model=CertificateVerifyResponse)
async def verify(number: str):
    return await verify_certificate(number)


@router.get(
    "/user/{user_id}",
    response_model=list[CertificateResponse],
    dependencies=[Depends(require_admin)],
)
async def user_certificates(user_id: str):
    return await list_user_certificates(user_id)


@router.get("/{certificate_id}", response_model=CertificateResponse)
async def get_one(
    certificate_id: str,
    payload: dict = Depends(get_current_user_payload),
):
    certificate = await get_certificate(certificate_id)
    ensure_owner_or_admin(certificate, payload)
    return certificate
