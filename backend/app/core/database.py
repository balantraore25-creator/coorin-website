"""
MongoDB avec le driver PyMongo Async (remplace Motor, déprécié).
Les noms exportés (client, db, *_collection) sont inchangés : les services
qui les importent n'ont pas à bouger.
"""

from pymongo import ASCENDING, AsyncMongoClient

from app.core.config import settings

client = AsyncMongoClient(
    settings.MONGO_URI,
    maxPoolSize=settings.MONGO_MAX_POOL_SIZE,
    serverSelectionTimeoutMS=settings.MONGO_TIMEOUT_MS,
)

db = client[settings.DATABASE_NAME]
database = db  # alias conservé

users_collection = db["users"]
courses_collection = db["courses"]
modules_collection = db["modules"]
lessons_collection = db["lessons"]
lesson_progress_collection = db["lesson_progress"]
enrollments_collection = db["enrollments"]
quizzes_collection = db["quizzes"]
questions_collection = db["questions"]
quiz_attempts_collection = db["quiz_attempts"]
certificates_collection = db["certificates"]
payments_collection = db["payments"]


async def ping_database():
    """Vérifie la connexion MongoDB."""
    return await db.command("ping")


async def ensure_indexes() -> None:
    """
    Crée les index au démarrage (idempotent).
    Les index UNIQUE échouent s'il existe déjà des doublons : teste d'abord
    sur une copie des données.
    """
    # Utilisateurs : e-mail et nom d'utilisateur uniques
    await users_collection.create_index("email", unique=True)
    await users_collection.create_index("username", unique=True)

    # Catalogue
    await courses_collection.create_index("instructor_id")
    await courses_collection.create_index([("active", ASCENDING), ("category", ASCENDING)])
    await modules_collection.create_index([("course_id", ASCENDING), ("order", ASCENDING)])
    await lessons_collection.create_index("module_id")

    # Une seule inscription par couple (utilisateur, cours)
    await enrollments_collection.create_index(
        [("user_id", ASCENDING), ("course_id", ASCENDING)], unique=True
    )
    await enrollments_collection.create_index("course_id")

    # Progression : une ligne par (inscription, leçon). Adapte les noms de champs.
    await lesson_progress_collection.create_index(
        [("enrollment_id", ASCENDING), ("lesson_id", ASCENDING)], unique=True
    )

    # Évaluations
    await quizzes_collection.create_index("lesson_id")
    await questions_collection.create_index([("quiz_id", ASCENDING), ("order", ASCENDING)])
    await quiz_attempts_collection.create_index([("user_id", ASCENDING), ("quiz_id", ASCENDING)])

    # Certificats et paiements
    await certificates_collection.create_index("certificate_number", unique=True)
    await certificates_collection.create_index(
        [("user_id", ASCENDING), ("course_id", ASCENDING)], unique=True
    )
    await payments_collection.create_index("transaction_id", unique=True)
    await payments_collection.create_index("user_id")


async def close_database() -> None:
    await client.close()
