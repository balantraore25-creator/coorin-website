from fastapi import HTTPException, status

from app.core.database import courses_collection, enrollments_collection
from app.schemas.course import CourseCreate, CourseUpdate
from app.services.access_service import is_admin, is_instructor
from app.services.common import not_found, now, oid, serialize, to_list
from app.services.content_cleanup import delete_course_content


def _visibility_filter(viewer: dict | None) -> dict:
    """Public : cours actifs. Formateur : + les siens. Administrateur : tout."""
    if is_admin(viewer):
        return {}
    if viewer and is_instructor(viewer):
        return {"$or": [{"active": True}, {"instructor_id": str(viewer["sub"])}]}
    return {"active": True}


def _is_visible(course: dict, viewer: dict | None) -> bool:
    if course.get("active", False) or is_admin(viewer):
        return True
    return bool(viewer) and is_instructor(viewer) and str(course.get("instructor_id")) == str(viewer["sub"])


def _validate_price(price: float | None) -> None:
    if price is not None and price < 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Price must be >= 0"
        )


async def _get_doc(course_id: str) -> dict:
    course = await courses_collection.find_one({"_id": oid(course_id, "course id")})
    if not course:
        raise not_found("Course")
    return course


async def create_course(data: CourseCreate) -> dict:
    if not data.instructor_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="instructor_id is required"
        )
    _validate_price(data.price)

    doc = {
        "title": data.title.strip(),
        "description": data.description.strip(),
        "category": data.category.strip(),
        "price": float(data.price),
        "instructor_id": str(data.instructor_id),
        "active": False,  # brouillon : le formateur l'active quand il est prêt
        "created_at": now(),
        "updated_at": None,
    }
    result = await courses_collection.insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize(doc)


async def get_course(course_id: str, viewer: dict | None = None) -> dict:
    course = await _get_doc(course_id)
    if not _is_visible(course, viewer):
        raise not_found("Course")  # un brouillon n'est pas révélé aux autres
    return serialize(course)


async def list_courses(viewer: dict | None = None) -> list[dict]:
    cursor = courses_collection.find(_visibility_filter(viewer)).sort("created_at", -1)
    return [serialize(c) for c in await to_list(cursor)]


async def list_courses_by_instructor(instructor_id: str, viewer: dict | None = None) -> list[dict]:
    query = {"$and": [{"instructor_id": instructor_id}, _visibility_filter(viewer)]}
    cursor = courses_collection.find(query).sort("created_at", -1)
    return [serialize(c) for c in await to_list(cursor)]


async def update_course(course_id: str, data: CourseUpdate) -> dict:
    course = await _get_doc(course_id)
    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    _validate_price(changes.get("price"))
    if not changes:
        return serialize(course)

    changes["updated_at"] = now()
    await courses_collection.update_one({"_id": course["_id"]}, {"$set": changes})
    return serialize(await _get_doc(course_id))


async def delete_course(course_id: str) -> dict:
    course = await _get_doc(course_id)

    # On ne détruit pas le parcours de personnes déjà inscrites
    if await enrollments_collection.count_documents({"course_id": course_id}):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Course has enrollments: deactivate it instead",
        )

    await delete_course_content(course_id)
    await courses_collection.delete_one({"_id": course["_id"]})
    return {"success": True, "message": "Course deleted"}


async def activate_course(course_id: str) -> None:
    course = await _get_doc(course_id)
    await courses_collection.update_one(
        {"_id": course["_id"]}, {"$set": {"active": True, "updated_at": now()}}
    )


async def deactivate_course(course_id: str) -> None:
    course = await _get_doc(course_id)
    await courses_collection.update_one(
        {"_id": course["_id"]}, {"$set": {"active": False, "updated_at": now()}}
    )
