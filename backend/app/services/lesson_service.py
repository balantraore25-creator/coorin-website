from app.core.database import lessons_collection, modules_collection
from app.schemas.lesson import LessonCreate
from app.services.common import not_found, now, oid, serialize, to_list
from app.services.content_cleanup import delete_lessons_tree


async def create_lesson(data: LessonCreate) -> dict:
    if not await modules_collection.find_one({"_id": oid(data.module_id, "module id")}):
        raise not_found("Module")

    doc = {
        "module_id": data.module_id,
        "title": data.title.strip(),
        "content": data.content,
        "video_url": data.video_url,
        "duration": max(data.duration, 0),
        "created_at": now(),
    }
    result = await lessons_collection.insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize(doc)


async def get_lesson(lesson_id: str) -> dict:
    lesson = await lessons_collection.find_one({"_id": oid(lesson_id, "lesson id")})
    if not lesson:
        raise not_found("Lesson")
    return serialize(lesson)


async def list_lessons_by_module(module_id: str) -> list[dict]:
    cursor = lessons_collection.find({"module_id": module_id}).sort("created_at", 1)
    return [serialize(lesson) for lesson in await to_list(cursor)]


async def delete_lesson(lesson_id: str) -> dict:
    if not await lessons_collection.find_one({"_id": oid(lesson_id, "lesson id")}):
        raise not_found("Lesson")
    await delete_lessons_tree([lesson_id])
    return {"success": True, "message": "Lesson deleted"}
