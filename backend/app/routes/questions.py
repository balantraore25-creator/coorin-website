from fastapi import APIRouter, Depends, HTTPException, status

from app.core.permissions import require_admin, require_instructor
from app.core.security import get_current_user_payload
from app.schemas.question import (
    QuestionCreate,
    QuestionPublic,
    QuestionResponse,
    QuestionUpdate,
)
from app.services.access_service import (
    course_id_for_quiz,
    ensure_can_edit_course,
    ensure_can_read_course_content,
)
from app.services.question_service import (
    create_question,
    delete_question,
    get_question,
    list_questions,
    list_questions_by_quiz,
    update_question,
)

router = APIRouter(prefix="/questions", tags=["Questions"])


async def _course_id_for_question(question_id: str) -> str:
    question = await get_question(question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question introuvable")
    return await course_id_for_quiz(question["quiz_id"])


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create(data: QuestionCreate, token: dict = Depends(require_instructor)):
    await ensure_can_edit_course(await course_id_for_quiz(data.quiz_id), token)
    return {"question_id": await create_question(data)}


# Contient les bonnes réponses : administration seulement
@router.get("/", response_model=list[QuestionResponse], dependencies=[Depends(require_admin)])
async def get_all():
    return await list_questions()


# Étudiants : sans correct_answer ni explanation (le response_model filtre ces champs)
@router.get("/quiz/{quiz_id}", response_model=list[QuestionPublic])
async def by_quiz(quiz_id: str, token: dict = Depends(get_current_user_payload)):
    await ensure_can_read_course_content(await course_id_for_quiz(quiz_id), token)
    return await list_questions_by_quiz(quiz_id)


# Formateurs : liste complète avec les bonnes réponses
@router.get("/quiz/{quiz_id}/full", response_model=list[QuestionResponse])
async def by_quiz_full(quiz_id: str, token: dict = Depends(require_instructor)):
    await ensure_can_edit_course(await course_id_for_quiz(quiz_id), token)
    return await list_questions_by_quiz(quiz_id)


@router.get("/{question_id}", response_model=QuestionResponse)
async def get_one(question_id: str, token: dict = Depends(require_instructor)):
    await ensure_can_edit_course(await _course_id_for_question(question_id), token)
    return await get_question(question_id)


@router.put("/{question_id}")
async def update(
    question_id: str,
    data: QuestionUpdate,
    token: dict = Depends(require_instructor),
):
    await ensure_can_edit_course(await _course_id_for_question(question_id), token)
    if data.quiz_id:
        await ensure_can_edit_course(await course_id_for_quiz(data.quiz_id), token)
    if not await update_question(question_id, data):
        raise HTTPException(status_code=404, detail="Question introuvable")
    return {"message": "Question mise à jour"}


@router.delete("/{question_id}")
async def delete(question_id: str, token: dict = Depends(require_instructor)):
    await ensure_can_edit_course(await _course_id_for_question(question_id), token)
    if not await delete_question(question_id):
        raise HTTPException(status_code=404, detail="Question introuvable")
    return {"message": "Question supprimée"}
