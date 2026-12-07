from fastapi import APIRouter, Depends, HTTPException, status

from app.core.permissions import require_admin, require_instructor
from app.core.security import get_current_user_payload
from app.schemas.quiz import QuizCreate, QuizResponse, QuizUpdate
from app.services.access_service import (
    course_id_for_lesson,
    course_id_for_quiz,
    ensure_can_edit_course,
    ensure_can_read_course_content,
)
from app.services.quiz_service import (
    create_quiz,
    delete_quiz,
    get_quiz,
    list_quizzes,
    list_quizzes_by_lesson,
    update_quiz,
)

router = APIRouter(prefix="/quizzes", tags=["Quizzes"])


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create(data: QuizCreate, token: dict = Depends(require_instructor)):
    await ensure_can_edit_course(await course_id_for_lesson(data.lesson_id), token)
    return {"quiz_id": await create_quiz(data)}


@router.get("/", response_model=list[QuizResponse], dependencies=[Depends(require_admin)])
async def get_all():
    return await list_quizzes()


@router.get("/lesson/{lesson_id}", response_model=list[QuizResponse])
async def by_lesson(lesson_id: str, token: dict = Depends(get_current_user_payload)):
    await ensure_can_read_course_content(await course_id_for_lesson(lesson_id), token)
    return await list_quizzes_by_lesson(lesson_id)


@router.get("/{quiz_id}", response_model=QuizResponse)
async def get_one(quiz_id: str, token: dict = Depends(get_current_user_payload)):
    await ensure_can_read_course_content(await course_id_for_quiz(quiz_id), token)
    quiz = await get_quiz(quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz introuvable")
    return quiz


@router.put("/{quiz_id}")
async def update(quiz_id: str, data: QuizUpdate, token: dict = Depends(require_instructor)):
    await ensure_can_edit_course(await course_id_for_quiz(quiz_id), token)
    if data.lesson_id:  # déplacer un quiz : on doit aussi gérer le cours de destination
        await ensure_can_edit_course(await course_id_for_lesson(data.lesson_id), token)
    if not await update_quiz(quiz_id, data):
        raise HTTPException(status_code=404, detail="Quiz introuvable")
    return {"message": "Quiz mis à jour"}


@router.delete("/{quiz_id}")
async def delete(quiz_id: str, token: dict = Depends(require_instructor)):
    await ensure_can_edit_course(await course_id_for_quiz(quiz_id), token)
    if not await delete_quiz(quiz_id):
        raise HTTPException(status_code=404, detail="Quiz introuvable")
    return {"message": "Quiz supprimé"}
