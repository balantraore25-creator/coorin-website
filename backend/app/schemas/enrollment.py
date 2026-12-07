from datetime import datetime

from app.schemas.base import BaseSchema


class EnrollmentCreate(BaseSchema):
    course_id: str
    # Renseigné par le serveur depuis le token : le client ne l'envoie pas
    user_id: str | None = None


class EnrollmentProgressUpdate(BaseSchema):
    progress: int


class EnrollmentResponse(BaseSchema):
    id: str
    user_id: str
    course_id: str
    status: str
    progress: int
    completed: bool
    certificate_issued: bool
    final_score: float | None = None
    enrollment_date: datetime
    completion_date: datetime | None = None


# ==========================================
# COURSE STUDENT RESPONSE
# ==========================================

class CourseStudentResponse(BaseSchema):
    user_id: str
    username: str | None = None
    email: str | None = None
    progress: int
    completed: bool
