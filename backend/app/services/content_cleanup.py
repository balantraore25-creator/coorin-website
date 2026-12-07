"""Suppression en cascade : cours -> modules -> leçons -> quiz -> questions et tentatives."""

from bson import ObjectId

from app.core.database import (
    lesson_progress_collection,
    lessons_collection,
    modules_collection,
    questions_collection,
    quiz_attempts_collection,
    quizzes_collection,
)


def _ids(values: list[str]) -> list[ObjectId]:
    return [ObjectId(v) for v in values if ObjectId.is_valid(v)]


async def delete_quizzes_tree(quiz_ids: list[str]) -> None:
    if not quiz_ids:
        return
    await questions_collection.delete_many({"quiz_id": {"$in": quiz_ids}})
    await quiz_attempts_collection.delete_many({"quiz_id": {"$in": quiz_ids}})
    await quizzes_collection.delete_many({"_id": {"$in": _ids(quiz_ids)}})


async def delete_lessons_tree(lesson_ids: list[str]) -> None:
    if not lesson_ids:
        return
    quiz_ids = [
        str(q["_id"])
        async for q in quizzes_collection.find({"lesson_id": {"$in": lesson_ids}}, {"_id": 1})
    ]
    await delete_quizzes_tree(quiz_ids)
    await lesson_progress_collection.delete_many({"lesson_id": {"$in": lesson_ids}})
    await lessons_collection.delete_many({"_id": {"$in": _ids(lesson_ids)}})


async def delete_modules_tree(module_ids: list[str]) -> None:
    if not module_ids:
        return
    lesson_ids = [
        str(lesson["_id"])
        async for lesson in lessons_collection.find({"module_id": {"$in": module_ids}}, {"_id": 1})
    ]
    await delete_lessons_tree(lesson_ids)
    await modules_collection.delete_many({"_id": {"$in": _ids(module_ids)}})


async def delete_course_content(course_id: str) -> None:
    module_ids = [
        str(m["_id"]) async for m in modules_collection.find({"course_id": course_id}, {"_id": 1})
    ]
    await delete_modules_tree(module_ids)
