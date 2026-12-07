from datetime import datetime

from app.schemas.base import BaseSchema


class ModuleCreate(BaseSchema):
    title: str
    description: str
    course_id: str
    order: int


class ModuleUpdate(BaseSchema):
    title: str | None = None
    description: str | None = None
    course_id: str | None = None
    order: int | None = None
    active: bool | None = None


class ModuleResponse(BaseSchema):
    id: str
    title: str
    description: str
    course_id: str
    order: int
    active: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None
