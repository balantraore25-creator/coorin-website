from fastapi import APIRouter, Depends, status

from app.core.permissions import (
    ensure_owner_or_admin,
    get_current_user_id,
    require_admin,
    require_instructor,
)
from app.core.security import get_current_user_payload
from app.schemas.enrollment import (
    EnrollmentCreate,
    EnrollmentResponse,
    EnrollmentProgressUpdate,
    CourseStudentResponse,
)
from app.services.enrollment_service import (
    enroll_user,
    unenroll_user,
    get_enrollment,
    get_user_enrollments,
    get_course_students,
    complete_enrollment,
    update_progress,
    count_enrollments,
    count_course_students,
    count_user_courses,
)

router = APIRouter(prefix="/enrollments", tags=["Enrollments"])


# --- Routes statiques AVANT /{enrollment_id} -------------------------------

@router.get("/me", response_model=list[EnrollmentResponse])
async def my_enrollments(user_id: str = Depends(get_current_user_id)):
    return await get_user_enrollments(user_id)


@router.get("/stats/count", dependencies=[Depends(require_admin)])
async def enrollment_count():
    return {"count": await count_enrollments()}


@router.get("/stats/course/{course_id}", dependencies=[Depends(require_instructor)])
async def course_student_count(course_id: str):
    return {"count": await count_course_students(course_id)}


@router.get("/stats/user/{user_id}", dependencies=[Depends(require_admin)])
async def user_course_count(user_id: str):
    return {"count": await count_user_courses(user_id)}


@router.get(
    "/user/{user_id}",
    response_model=list[EnrollmentResponse],
    dependencies=[Depends(require_admin)],
)
async def get_enrollments_by_user(user_id: str):
    return await get_user_enrollments(user_id)


@router.get(
    "/course/{course_id}",
    response_model=list[CourseStudentResponse],
    dependencies=[Depends(require_instructor)],
)
async def get_students_by_course(course_id: str):
    return await get_course_students(course_id)


# --- CRUD -------------------------------------------------------------------

# EnrollmentCreate ne doit plus contenir user_id : il vient du token.
@router.post(
    "/",
    response_model=EnrollmentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_enrollment(
    data: EnrollmentCreate,
    user_id: str = Depends(get_current_user_id),
):
    return await enroll_user(user_id, data.course_id)


@router.get("/{enrollment_id}", response_model=EnrollmentResponse)
async def get_one_enrollment(
    enrollment_id: str,
    payload: dict = Depends(get_current_user_payload),
):
    enrollment = await get_enrollment(enrollment_id)
    ensure_owner_or_admin(enrollment, payload)  # adapte le champ "user_id"
    return enrollment


@router.delete("/{enrollment_id}")
async def delete_enrollment(
    enrollment_id: str,
    payload: dict = Depends(get_current_user_payload),
):
    enrollment = await get_enrollment(enrollment_id)
    ensure_owner_or_admin(enrollment, payload)
    return await unenroll_user(enrollment_id)


# La progression et la complétion sont calculées côté serveur
# (progress_service / grade_quiz) : un client ne doit pas pouvoir les forcer.
@router.patch("/{enrollment_id}/complete", dependencies=[Depends(require_admin)])
async def complete(enrollment_id: str):
    await complete_enrollment(enrollment_id)
    return {"success": True, "message": "Enrollment completed"}


@router.patch("/{enrollment_id}/progress", dependencies=[Depends(require_admin)])
async def update_enrollment_progress(
    enrollment_id: str,
    data: EnrollmentProgressUpdate,
):
    await update_progress(enrollment_id, data.progress)
    return {"success": True, "message": "Progress updated"}
