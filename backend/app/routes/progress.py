from fastapi import APIRouter, Depends, HTTPException

from app.core.permissions import (
    ensure_owner_or_admin,
    ensure_self_or_admin,
    get_current_user_id,
    require_admin,
)
from app.core.security import get_current_user_payload
from app.services.enrollment_service import get_enrollment
from app.services.lesson_progress_service import mark_lesson_completed
from app.services.progress_service import (
    calculate_course_progress,
    update_progress,
    complete_course,
    calculate_global_progress,
    award_certificate,
)

router = APIRouter(prefix="/progress", tags=["Progress"])


# L'utilisateur vient du token ; la leçon doit appartenir à un cours auquel il est inscrit
@router.post("/lessons/{lesson_id}/complete")
async def complete_lesson(
    lesson_id: str,
    user_id: str = Depends(get_current_user_id),
):
    return await mark_lesson_completed(user_id, lesson_id)


@router.get("/me")
async def my_global_progress(user_id: str = Depends(get_current_user_id)):
    return await calculate_global_progress(user_id)


@router.get("/user/{user_id}")
async def global_progress(
    user_id: str,
    payload: dict = Depends(get_current_user_payload),
):
    ensure_self_or_admin(user_id, payload)
    return await calculate_global_progress(user_id)


@router.get("/course/{enrollment_id}")
async def course_progress(
    enrollment_id: str,
    payload: dict = Depends(get_current_user_payload),
):
    enrollment = await get_enrollment(enrollment_id)
    ensure_owner_or_admin(enrollment, payload)  # adapte le champ "user_id"
    return {"progress": await calculate_course_progress(enrollment_id)}


# Écritures : réservées à l'administration (le calcul normal passe par le serveur)
@router.patch("/update/{enrollment_id}", dependencies=[Depends(require_admin)])
async def update(enrollment_id: str):
    return {"progress": await update_progress(enrollment_id)}


@router.patch("/complete/{enrollment_id}", dependencies=[Depends(require_admin)])
async def complete(enrollment_id: str):
    if not await complete_course(enrollment_id):
        raise HTTPException(status_code=404, detail="Inscription introuvable")
    return {"message": "Cours terminé"}


@router.post("/certificate/{enrollment_id}", dependencies=[Depends(require_admin)])
async def certificate(enrollment_id: str):
    return await award_certificate(enrollment_id)
