from datetime import datetime

from app.schemas.base import BaseSchema


class LessonCreate(BaseSchema):
    module_id: str
    title: str
    content: str
    video_url: str | None = None
    duration: int = 0


class LessonResponse(BaseSchema):
    id: str
    module_id: str
    title: str
    content: str
    video_url: str | None
    duration: int
    created_at: datetime


# Liste d'un module : sans contenu ni vidéo (réservés aux inscrits)
class LessonSummary(BaseSchema):
    id: str
    module_id: str
    title: str
    duration: int
    created_at: datetime
