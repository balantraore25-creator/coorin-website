from app.core.database import courses_collection, modules_collection
from app.schemas.module import ModuleCreate
from app.services.common import not_found, now, oid, serialize, to_list
from app.services.content_cleanup import delete_modules_tree


async def create_module(data: ModuleCreate) -> dict:
    if not await courses_collection.find_one({"_id": oid(data.course_id, "course id")}):
        raise not_found("Course")

    doc = {
        "title": data.title.strip(),
        "description": data.description.strip(),
        "course_id": data.course_id,
        "order": data.order,
        "active": True,
        "created_at": now(),
        "updated_at": None,
    }
    result = await modules_collection.insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize(doc)


async def get_module(module_id: str) -> dict:
    module = await modules_collection.find_one({"_id": oid(module_id, "module id")})
    if not module:
        raise not_found("Module")
    return serialize(module)


async def list_modules_by_course(course_id: str) -> list[dict]:
    cursor = modules_collection.find({"course_id": course_id}).sort("order", 1)
    return [serialize(m) for m in await to_list(cursor)]


async def delete_module(module_id: str) -> dict:
    module = await modules_collection.find_one({"_id": oid(module_id, "module id")})
    if not module:
        raise not_found("Module")
    await delete_modules_tree([module_id])
    return {"success": True, "message": "Module deleted"}
