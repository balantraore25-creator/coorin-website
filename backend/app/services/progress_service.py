"""
Progression = leçons terminées / leçons du cours.
Un cours est terminé quand toutes les leçons sont terminées ET tous les quiz actifs réussis :
l'attestation est alors délivrée automatiquement.
"""

from fastapi import HTTPException, status

from app.core.database import (
    certificates_collection,
    enrollments_collection,
    lesson_progress_collection,
    lessons_collection,
    modules_collection,
    quiz_attempts_collection,
    quizzes_collection,
)
from app.services.certificate_service import issue_certificate
from app.services.common import not_found, now, oid, serialize, to_list
from app.services.grading import course_is_complete


async def _get_enrollment(enrollment_id: str) -> dict:
    enrollment = await enrollments_collection.find_one({"_id": oid(enrollment_id, "enrollment id")})
    if not enrollment:
        raise not_found("Enrollment")
    return enrollment


async def _lesson_ids_of_course(course_id: str) -> list[str]:
    module_ids = [
        str(m["_id"]) async for m in modules_collection.find({"course_id": course_id}, {"_id": 1})
    ]
    if not module_ids:
        return []
    return [
        str(lesson["_id"])
        async for lesson in lessons_collection.find({"module_id": {"$in": module_ids}}, {"_id": 1})
    ]


async def _stats(enrollment: dict) -> tuple[int, int]:
    """(leçons terminées, leçons au total)"""
    lesson_ids = await _lesson_ids_of_course(enrollment["course_id"])
    if not lesson_ids:
        return 0, 0
    done = await lesson_progress_collection.count_documents(
        {"enrollment_id": str(enrollment["_id"]), "lesson_id": {"$in": lesson_ids}}
    )
    return done, len(lesson_ids)


def _percent(done: int, total: int) -> int:
    return min(round(100 * done / total), 100) if total else 0


async def calculate_course_progress(enrollment_id: str) -> int:
    done, total = await _stats(await _get_enrollment(enrollment_id))
    return _percent(done, total)


async def refresh_progress(enrollment_id: str) -> dict:
    """Recalcule, enregistre, et déclenche la fin de cours si toutes les conditions sont réunies."""
    enrollment = await _get_enrollment(enrollment_id)
    done, total = await _stats(enrollment)
    progress = _percent(done, total)

    await enrollments_collection.update_one(
        {"_id": enrollment["_id"]}, {"$set": {"progress": progress}}
    )
    await evaluate_completion(enrollment_id)
    return {"progress": progress, "completed_lessons": done, "total_lessons": total}


async def update_progress(enrollment_id: str) -> int:
    return (await refresh_progress(enrollment_id))["progress"]


async def evaluate_completion(enrollment_id: str) -> bool:
    enrollment = await _get_enrollment(enrollment_id)
    if enrollment.get("completed"):
        return True

    done, total = await _stats(enrollment)
    if total == 0:
        return False

    lesson_ids = await _lesson_ids_of_course(enrollment["course_id"])
    quizzes = await to_list(
        quizzes_collection.find(
            {"lesson_id": {"$in": lesson_ids}, "active": {"$ne": False}}, {"_id": 1}
        )
    )

    passed_flags: list[bool] = []
    best_scores: list[float] = []
    for quiz in quizzes:
        best = await to_list(
            quiz_attempts_collection.find(
                {"user_id": enrollment["user_id"], "quiz_id": str(quiz["_id"]), "passed": True}
            )
            .sort("percentage", -1)
            .limit(1)
        )
        passed_flags.append(bool(best))
        if best:
            best_scores.append(best[0]["percentage"])

    if not course_is_complete(_percent(done, total), passed_flags):
        return False

    await enrollments_collection.update_one(
        {"_id": enrollment["_id"]},
        {
            "$set": {
                "completed": True,
                "status": "completed",
                "completion_date": now(),
                "final_score": round(sum(best_scores) / len(best_scores), 2) if best_scores else None,
            }
        },
    )
    await award_certificate(enrollment_id)
    return True


async def complete_course(enrollment_id: str) -> bool:
    """Fin de cours forcée par l'administration."""
    result = await enrollments_collection.update_one(
        {"_id": oid(enrollment_id, "enrollment id")},
        {"$set": {"completed": True, "status": "completed", "completion_date": now(), "progress": 100}},
    )
    return result.matched_count > 0


async def award_certificate(enrollment_id: str) -> dict:
    enrollment = await _get_enrollment(enrollment_id)
    if not enrollment.get("completed"):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="The course is not completed"
        )

    certificate = await issue_certificate(enrollment["user_id"], enrollment["course_id"])
    await enrollments_collection.update_one(
        {"_id": enrollment["_id"]}, {"$set": {"certificate_issued": True}}
    )
    return certificate


async def calculate_global_progress(user_id: str) -> dict:
    enrollments = await to_list(enrollments_collection.find({"user_id": user_id}))
    progresses = [e.get("progress", 0) for e in enrollments]
    return {
        "enrollments": len(enrollments),
        "completed": sum(1 for e in enrollments if e.get("completed")),
        "average_progress": round(sum(progresses) / len(progresses), 1) if progresses else 0,
        "certificates": await certificates_collection.count_documents({"user_id": user_id}),
    }
