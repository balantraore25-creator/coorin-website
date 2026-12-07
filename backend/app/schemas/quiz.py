from datetime import datetime

from app.schemas.base import BaseSchema


class QuizCreate(BaseSchema):
    lesson_id: str
    title: str
    description: str
    passing_score: int = 70
    time_limit: int | None = None
    max_attempts: int = 3


class QuizUpdate(BaseSchema):
    lesson_id: str | None = None
    title: str | None = None
    description: str | None = None
    passing_score: int | None = None
    time_limit: int | None = None
    max_attempts: int | None = None
    active: bool | None = None


class QuizResponse(BaseSchema):
    id: str
    lesson_id: str
    title: str
    description: str
    passing_score: int
    time_limit: int | None = None
    max_attempts: int
    active: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None
