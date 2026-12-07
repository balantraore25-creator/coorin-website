from datetime import datetime
from app.schemas.base import BaseSchema


class CourseCreate(BaseSchema):
    title: str
    description: str
    category: str
    price: float = 0
    # Renseigné par le serveur depuis le token : le client ne l'envoie pas
    instructor_id: str | None = None


class CourseUpdate(BaseSchema):
    title: str | None = None
    description: str | None = None
    category: str | None = None
    price: float | None = None


class CourseResponse(BaseSchema):
    id: str
    title: str
    description: str
    category: str
    instructor_id: str
    active: bool
    price: float
    created_at: datetime
