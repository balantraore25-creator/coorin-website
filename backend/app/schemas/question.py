from typing import Optional

from pydantic import BaseModel


class QuestionCreate(BaseModel):

    quiz_id: str

    question: str

    options: list[str]

    correct_answer: str

    explanation: Optional[str] = None

    points: int = 1

    order: int = 1


class QuestionUpdate(BaseModel):

    quiz_id: Optional[str] = None

    question: Optional[str] = None

    options: Optional[list[str]] = None

    correct_answer: Optional[str] = None

    explanation: Optional[str] = None

    points: Optional[int] = None

    order: Optional[int] = None

    active: Optional[bool] = None


# Réponse complète : réservée aux formateurs et administrateurs
class QuestionResponse(BaseModel):

    id: str

    quiz_id: str

    question: str

    options: list[str]

    correct_answer: str

    explanation: Optional[str] = None

    points: int

    order: int

    active: bool

    created_at: Optional[str] = None

    updated_at: Optional[str] = None


# Réponse pour les étudiants : SANS correct_answer ni explanation
class QuestionPublic(BaseModel):

    id: str

    quiz_id: str

    question: str

    options: list[str]

    points: int

    order: int

    active: bool
