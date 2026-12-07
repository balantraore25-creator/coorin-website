# app/routes/courses.py

from fastapi import APIRouter, Depends, status

from app.core.permissions import get_optional_user_payload, require_instructor
from app.schemas.course import CourseCreate, CourseResponse, CourseUpdate
from app.services.access_service import ensure_can_edit_course
from app.services.course_service import (
    activate_course,
    create_course,
    deactivate_course,
    delete_course,
    get_course,
    list_courses,
    list_courses_by_instructor,
    update_course,
)

router = APIRouter(prefix="/courses", tags=["Courses"])

# Catalogue public : seuls les cours actifs. Un formateur voit aussi ses brouillons,
# un administrateur voit tout. Écriture : formateur propriétaire ou administrateur.


@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create(data: CourseCreate, payload: dict = Depends(require_instructor)):
    # L'instructeur est toujours l'utilisateur connecté
    return await create_course(data.model_copy(update={"instructor_id": str(payload["sub"])}))


@router.get("/", response_model=list[CourseResponse])
async def get_all_courses(viewer: dict | None = Depends(get_optional_user_payload)):
    return await list_courses(viewer)


@router.get("/instructor/{instructor_id}", response_model=list[CourseResponse])
async def get_courses_by_instructor(
    instructor_id: str,
    viewer: dict | None = Depends(get_optional_user_payload),
):
    return await list_courses_by_instructor(instructor_id, viewer)


@router.get("/{course_id}", response_model=CourseResponse)
async def get_one_course(
    course_id: str,
    viewer: dict | None = Depends(get_optional_user_payload),
):
    return await get_course(course_id, viewer)


@router.put("/{course_id}", response_model=CourseResponse)
async def update(
    course_id: str,
    data: CourseUpdate,
    payload: dict = Depends(require_instructor),
):
    await ensure_can_edit_course(course_id, payload)
    return await update_course(course_id, data)


@router.delete("/{course_id}")
async def delete(course_id: str, payload: dict = Depends(require_instructor)):
    await ensure_can_edit_course(course_id, payload)
    return await delete_course(course_id)


@router.patch("/{course_id}/activate")
async def activate(course_id: str, payload: dict = Depends(require_instructor)):
    await ensure_can_edit_course(course_id, payload)
    await activate_course(course_id)
    return {"success": True, "message": "Course activated"}


@router.patch("/{course_id}/deactivate")
async def deactivate(course_id: str, payload: dict = Depends(require_instructor)):
    await ensure_can_edit_course(course_id, payload)
    await deactivate_course(course_id)
    return {"success": True, "message": "Course deactivated"}
