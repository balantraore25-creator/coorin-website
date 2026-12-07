from fastapi import APIRouter, Depends, status

from app.core.permissions import require_instructor
from app.core.security import get_current_user_payload
from app.schemas.lesson import LessonCreate, LessonResponse, LessonSummary
from app.services.access_service import (
    course_id_for_lesson,
    course_id_for_module,
    ensure_can_edit_course,
    ensure_can_read_course_content,
    ensure_course_visible,
)
from app.services.lesson_service import (
    create_lesson,
    delete_lesson,
    get_lesson,
    list_lessons_by_module,
)

router = APIRouter(prefix="/lessons", tags=["Lessons"])


@router.post("/", response_model=LessonResponse, status_code=status.HTTP_201_CREATED)
async def create(payload: LessonCreate, token: dict = Depends(require_instructor)):
    await ensure_can_edit_course(await course_id_for_module(payload.module_id), token)
    return await create_lesson(payload)


# Titres et durées pour tout utilisateur connecté (aperçu du programme) :
# LessonSummary retire le contenu et la vidéo.
@router.get("/module/{module_id}", response_model=list[LessonSummary])
async def get_by_module(module_id: str, token: dict = Depends(get_current_user_payload)):
    await ensure_course_visible(await course_id_for_module(module_id), token)
    return await list_lessons_by_module(module_id)


# Contenu complet : inscrits, formateur propriétaire et administrateurs
@router.get("/{lesson_id}", response_model=LessonResponse)
async def get_one(lesson_id: str, token: dict = Depends(get_current_user_payload)):
    await ensure_can_read_course_content(await course_id_for_lesson(lesson_id), token)
    return await get_lesson(lesson_id)


@router.delete("/{lesson_id}")
async def remove(lesson_id: str, token: dict = Depends(require_instructor)):
    await ensure_can_edit_course(await course_id_for_lesson(lesson_id), token)
    return await delete_lesson(lesson_id)
