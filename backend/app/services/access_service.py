"""Qui a le droit de voir ou de modifier quoi : propriétaire d'un cours, inscrit, administrateur."""

from fastapi import HTTPException, status

from app.core.database import (
    courses_collection,
    enrollments_collection,
    lessons_collection,
    modules_collection,
    quizzes_collection,
)
from app.services.common import not_found, oid


def _has_role(payload: dict | None, role: str) -> bool:
    return bool(payload) and (
        role in payload.get("roles", []) or payload.get("role") == role
    )


def is_admin(payload: dict | None) -> bool:
    return _has_role(payload, "admin")


def is_instructor(payload: dict | None) -> bool:
    return _has_role(payload, "instructor") or is_admin(payload)


def can_manage_course(course: dict, payload: dict | None) -> bool:
    if payload is None:
        return False
    if is_admin(payload):
        return True
    return is_instructor(payload) and str(course.get("instructor_id")) == str(payload["sub"])


async def get_course_doc(course_id: str) -> dict:
    course = await courses_collection.find_one({"_id": oid(course_id, "course id")})
    if not course:
        raise not_found("Course")
    return course


async def ensure_can_edit_course(course_id: str, payload: dict) -> dict:
    course = await get_course_doc(course_id)
    if not can_manage_course(course, payload):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Accès refusé")
    return course


async def ensure_course_visible(course_id: str, payload: dict | None = None) -> dict:
    """Un cours inactif n'existe que pour son formateur et les administrateurs."""
    course = await get_course_doc(course_id)
    if course.get("active", False) or can_manage_course(course, payload):
        return course
    raise not_found("Course")


async def ensure_can_read_course_content(course_id: str, payload: dict) -> dict:
    """Leçons, quiz et questions : réservés aux inscrits, au formateur et aux administrateurs."""
    course = await get_course_doc(course_id)
    if can_manage_course(course, payload):
        return course
    enrolled = await enrollments_collection.find_one(
        {"user_id": str(payload["sub"]), "course_id": course_id}
    )
    if not enrolled:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Enrollment required")
    return course


async def course_id_for_module(module_id: str) -> str:
    module = await modules_collection.find_one({"_id": oid(module_id, "module id")})
    if not module:
        raise not_found("Module")
    return str(module["course_id"])


async def course_id_for_lesson(lesson_id: str) -> str:
    lesson = await lessons_collection.find_one({"_id": oid(lesson_id, "lesson id")})
    if not lesson:
        raise not_found("Lesson")
    return await course_id_for_module(str(lesson["module_id"]))


async def course_id_for_quiz(quiz_id: str) -> str:
    quiz = await quizzes_collection.find_one({"_id": oid(quiz_id, "quiz id")})
    if not quiz:
        raise not_found("Quiz")
    return await course_id_for_lesson(str(quiz["lesson_id"]))
