from fastapi import APIRouter, Depends

from app.core.permissions import ensure_owner_or_admin, get_current_user_id
from app.core.security import get_current_user_payload
from app.schemas.quiz_attempt import QuizAttemptResponse, QuizSubmit
from app.services.enrollment_service import get_enrollment
from app.services.quiz_grading_service import grade_quiz

router = APIRouter(prefix="/attempts", tags=["Quiz Attempts"])


# L'utilisateur vient du token ; l'inscription doit lui appartenir.
@router.post("/{quiz_id}/submit", response_model=QuizAttemptResponse)
async def submit_quiz(
    quiz_id: str,
    payload: QuizSubmit,
    enrollment_id: str,
    user_id: str = Depends(get_current_user_id),
    token: dict = Depends(get_current_user_payload),
):
    enrollment = await get_enrollment(enrollment_id)
    ensure_owner_or_admin(enrollment, token)  # adapte le champ "user_id"

    return await grade_quiz(
        user_id=user_id,
        quiz_id=quiz_id,
        enrollment_id=enrollment_id,
        submitted_answers=[answer.model_dump() for answer in payload.answers],
    )
