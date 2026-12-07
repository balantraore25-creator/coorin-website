"""Marquer une leçon comme terminée ; le calcul de progression est dans progress_service."""

from fastapi import HTTPException, status

from app.core.database import (
    enrollments_collection,
    lesson_progress_collection,
    lessons_collection,
    modules_collection,
)
from app.services.common import not_found, now, oid
from app.services.progress_service import refresh_progress


async def mark_lesson_completed(user_id: str, lesson_id: str) -> dict:
    lesson = await lessons_collection.find_one({"_id": oid(lesson_id, "lesson id")})
    if not lesson:
        raise not_found("Lesson")

    module = await modules_collection.find_one({"_id": oid(str(lesson["module_id"]), "module id")})
    if not module:
        raise not_found("Module")

    course_id = str(module["course_id"])

    # Seule une personne inscrite au cours peut faire avancer sa progression
    enrollment = await enrollments_collection.find_one({"user_id": user_id, "course_id": course_id})
    if not enrollment:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enrolled")

    enrollment_id = str(enrollment["_id"])

    # Idempotent : terminer deux fois la même leçon ne change rien
    await lesson_progress_collection.update_one(
        {"enrollment_id": enrollment_id, "lesson_id": lesson_id},
        {"$setOnInsert": {"user_id": user_id, "course_id": course_id, "completed_at": now()}},
        upsert=True,
    )

    stats = await refresh_progress(enrollment_id)
    return {"success": True, **stats}
