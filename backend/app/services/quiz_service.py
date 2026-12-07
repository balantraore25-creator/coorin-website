from fastapi import HTTPException, status

from app.core.database import lessons_collection, quizzes_collection
from app.schemas.quiz import QuizCreate, QuizUpdate
from app.services.common import not_found, now, oid, serialize, to_list
from app.services.content_cleanup import delete_quizzes_tree


def _invalid(detail: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=detail)


def _validate(passing_score, max_attempts, time_limit) -> None:
    if passing_score is not None and not 0 <= passing_score <= 100:
        raise _invalid("passing_score must be between 0 and 100")
    if max_attempts is not None and max_attempts < 1:
        raise _invalid("max_attempts must be at least 1")
    if time_limit is not None and time_limit < 1:
        raise _invalid("time_limit must be at least 1")


async def _ensure_lesson(lesson_id: str) -> None:
    if not await lessons_collection.find_one({"_id": oid(lesson_id, "lesson id")}):
        raise not_found("Lesson")


async def create_quiz(data: QuizCreate) -> str:
    await _ensure_lesson(data.lesson_id)
    _validate(data.passing_score, data.max_attempts, data.time_limit)

    doc = {
        "lesson_id": data.lesson_id,
        "title": data.title.strip(),
        "description": data.description.strip(),
        "passing_score": data.passing_score,
        "time_limit": data.time_limit,
        "max_attempts": data.max_attempts,
        "active": True,
        "created_at": now(),
        "updated_at": None,
    }
    result = await quizzes_collection.insert_one(doc)
    return str(result.inserted_id)


async def get_quiz(quiz_id: str) -> dict | None:
    return serialize(await quizzes_collection.find_one({"_id": oid(quiz_id, "quiz id")}))


async def update_quiz(quiz_id: str, data: QuizUpdate) -> bool:
    quiz = await quizzes_collection.find_one({"_id": oid(quiz_id, "quiz id")})
    if not quiz:
        return False

    changes = data.model_dump(exclude_unset=True)
    # time_limit peut être remis à None (pas de limite) ; les autres champs ne le peuvent pas
    changes = {k: v for k, v in changes.items() if v is not None or k == "time_limit"}
    if "lesson_id" in changes:
        await _ensure_lesson(changes["lesson_id"])
    _validate(changes.get("passing_score"), changes.get("max_attempts"), changes.get("time_limit"))
    if not changes:
        return True

    changes["updated_at"] = now()
    await quizzes_collection.update_one({"_id": quiz["_id"]}, {"$set": changes})
    return True


async def delete_quiz(quiz_id: str) -> bool:
    if not await quizzes_collection.find_one({"_id": oid(quiz_id, "quiz id")}):
        return False
    await delete_quizzes_tree([quiz_id])
    return True


async def list_quizzes() -> list[dict]:
    cursor = quizzes_collection.find({}).sort("created_at", -1)
    return [serialize(q) for q in await to_list(cursor)]


async def list_quizzes_by_lesson(lesson_id: str) -> list[dict]:
    cursor = quizzes_collection.find({"lesson_id": lesson_id}).sort("created_at", 1)
    return [serialize(q) for q in await to_list(cursor)]
