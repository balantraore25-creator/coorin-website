from fastapi import HTTPException, status

from app.core.database import (
    enrollments_collection,
    questions_collection,
    quiz_attempts_collection,
    quizzes_collection,
)
from app.services.access_service import course_id_for_quiz
from app.services.common import not_found, now, oid, to_list
from app.services.grading import compute_grade
from app.services.progress_service import evaluate_completion


async def grade_quiz(
    *,
    user_id: str,
    quiz_id: str,
    enrollment_id: str,
    submitted_answers: list[dict],
) -> dict:
    quiz = await quizzes_collection.find_one({"_id": oid(quiz_id, "quiz id")})
    if not quiz or not quiz.get("active", True):
        raise not_found("Quiz")

    enrollment = await enrollments_collection.find_one({"_id": oid(enrollment_id, "enrollment id")})
    if not enrollment:
        raise not_found("Enrollment")
    if str(enrollment["user_id"]) != str(user_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Accès refusé")

    # L'inscription doit être celle du cours auquel appartient le quiz
    if enrollment["course_id"] != await course_id_for_quiz(quiz_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Enrollment does not match this quiz",
        )

    used = await quiz_attempts_collection.count_documents({"user_id": user_id, "quiz_id": quiz_id})
    if used >= quiz.get("max_attempts", 3):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Maximum number of attempts reached"
        )

    questions = await to_list(
        questions_collection.find({"quiz_id": quiz_id, "active": {"$ne": False}})
    )
    if not questions:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Quiz has no questions")

    grade = compute_grade(
        questions,
        {a["question_id"]: a["selected_answer"] for a in submitted_answers},
        quiz.get("passing_score", 70),
    )

    attempt = {
        "user_id": user_id,
        "quiz_id": quiz_id,
        "enrollment_id": enrollment_id,
        "answers": grade["answers"],
        "score": grade["score"],
        "max_score": grade["max_score"],
        "percentage": grade["percentage"],
        "passed": grade["passed"],
        "submitted_at": now(),
    }
    result = await quiz_attempts_collection.insert_one(attempt)

    # Un quiz réussi peut terminer le cours et délivrer l'attestation
    if grade["passed"]:
        await evaluate_completion(enrollment_id)

    return {
        "id": str(result.inserted_id),
        "score": grade["score"],
        "max_score": grade["max_score"],
        "percentage": grade["percentage"],
        "passed": grade["passed"],
        "submitted_at": attempt["submitted_at"],
    }
