from fastapi import HTTPException, status

from app.core.database import (
    certificates_collection,
    courses_collection,
    enrollments_collection,
    lesson_progress_collection,
    payments_collection,
    users_collection,
)
from app.services.common import not_found, now, oid, serialize, to_list


async def _get_doc(enrollment_id: str) -> dict:
    enrollment = await enrollments_collection.find_one({"_id": oid(enrollment_id, "enrollment id")})
    if not enrollment:
        raise not_found("Enrollment")
    return enrollment


async def enroll_user(user_id: str, course_id: str, *, skip_payment_check: bool = False) -> dict:
    course = await courses_collection.find_one({"_id": oid(course_id, "course id")})
    if not course or not course.get("active", False):
        raise not_found("Course")

    # Cours payant : une transaction confirmée est obligatoire (vérifié côté serveur)
    if course.get("price", 0) > 0 and not skip_payment_check:
        paid = await payments_collection.find_one(
            {"user_id": user_id, "course_id": course_id, "status": "paid"}
        )
        if not paid:
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED, detail="Payment required"
            )

    if await enrollments_collection.find_one({"user_id": user_id, "course_id": course_id}):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already enrolled")

    doc = {
        "user_id": user_id,
        "course_id": course_id,
        "status": "active",
        "progress": 0,
        "completed": False,
        "certificate_issued": False,
        "final_score": None,
        "enrollment_date": now(),
        "completion_date": None,
    }
    result = await enrollments_collection.insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize(doc)


async def unenroll_user(enrollment_id: str) -> dict:
    enrollment = await _get_doc(enrollment_id)

    # Une attestation délivrée garde sa trace : on n'efface pas ce parcours
    if enrollment.get("certificate_issued"):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A certificate was issued for this enrollment",
        )

    await lesson_progress_collection.delete_many({"enrollment_id": enrollment_id})
    await enrollments_collection.delete_one({"_id": enrollment["_id"]})
    return {"success": True, "message": "Unenrolled"}


async def get_enrollment(enrollment_id: str) -> dict:
    return serialize(await _get_doc(enrollment_id))


async def get_user_enrollments(user_id: str) -> list[dict]:
    cursor = enrollments_collection.find({"user_id": user_id}).sort("enrollment_date", -1)
    return [serialize(e) for e in await to_list(cursor)]


async def get_course_students(course_id: str) -> list[dict]:
    enrollments = await to_list(enrollments_collection.find({"course_id": course_id}))
    students = []
    for enrollment in enrollments:
        user = await users_collection.find_one({"_id": oid(enrollment["user_id"], "user id")})
        students.append(
            {
                "user_id": enrollment["user_id"],
                "username": user["username"] if user else None,
                "email": user["email"] if user else None,
                "progress": enrollment.get("progress", 0),
                "completed": enrollment.get("completed", False),
            }
        )
    return students


async def complete_enrollment(enrollment_id: str) -> None:
    enrollment = await _get_doc(enrollment_id)
    await enrollments_collection.update_one(
        {"_id": enrollment["_id"]},
        {
            "$set": {
                "completed": True,
                "status": "completed",
                "progress": 100,
                "completion_date": now(),
            }
        },
    )


async def update_progress(enrollment_id: str, progress: int) -> None:
    """Fixe la progression à la main (administration). Le calcul normal : progress_service."""
    if not 0 <= progress <= 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="progress must be between 0 and 100",
        )
    enrollment = await _get_doc(enrollment_id)
    await enrollments_collection.update_one(
        {"_id": enrollment["_id"]}, {"$set": {"progress": progress}}
    )


async def count_enrollments() -> int:
    return await enrollments_collection.count_documents({})


async def count_course_students(course_id: str) -> int:
    return await enrollments_collection.count_documents({"course_id": course_id})


async def count_user_courses(user_id: str) -> int:
    return await enrollments_collection.count_documents({"user_id": user_id})


async def count_user_certificates(user_id: str) -> int:
    return await certificates_collection.count_documents({"user_id": user_id})
