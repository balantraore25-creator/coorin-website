"""Scénario complet : formateur, étudiant, inscription, leçon, quiz, attestation, paiement."""

from httpx import ASGITransport, AsyncClient

from app.core.database import users_collection
from app.main import app

PASSWORD = "Str0ng!Pass"


def new_client() -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


async def login_with_role(c: AsyncClient, name: str, role: str) -> None:
    user = {"username": name, "email": f"{name}@example.com", "password": PASSWORD}
    assert (await c.post("/api/auth/register", json=user)).status_code == 201
    # Le rôle est choisi par l'administration, jamais à l'inscription
    await users_collection.update_one({"email": user["email"]}, {"$set": {"role": role, "roles": [role]}})
    r = await c.post("/api/auth/login", json={"email": user["email"], "password": PASSWORD})
    assert r.status_code == 200, r.text


async def build_course(teacher: AsyncClient, price: float = 0) -> dict:
    r = await teacher.post(
        "/api/courses/",
        json={"title": "Algèbre", "description": "Bases", "category": "maths", "price": price},
    )
    assert r.status_code == 201, r.text
    course = r.json()
    assert course["active"] is False  # brouillon

    assert (await teacher.patch(f"/api/courses/{course['id']}/activate")).status_code == 200

    r = await teacher.post(
        "/api/modules/",
        json={"title": "M1", "description": "d", "course_id": course["id"], "order": 1},
    )
    assert r.status_code == 201, r.text
    module = r.json()

    r = await teacher.post(
        "/api/lessons/",
        json={"module_id": module["id"], "title": "L1", "content": "Texte", "duration": 5},
    )
    assert r.status_code == 201, r.text
    lesson = r.json()

    r = await teacher.post(
        "/api/quizzes/",
        json={"lesson_id": lesson["id"], "title": "Q1", "description": "d", "passing_score": 50},
    )
    assert r.status_code == 201, r.text
    quiz_id = r.json()["quiz_id"]

    r = await teacher.post(
        "/api/questions/",
        json={"quiz_id": quiz_id, "question": "2 + 2 ?", "options": ["3", "4"], "correct_answer": "4"},
    )
    assert r.status_code == 201, r.text

    return {"course": course["id"], "lesson": lesson["id"], "quiz": quiz_id, "question": r.json()["question_id"]}


async def submit(student: AsyncClient, ids: dict, enrollment_id: str, answer: str):
    return await student.post(
        f"/api/attempts/{ids['quiz']}/submit",
        params={"enrollment_id": enrollment_id},
        json={"answers": [{"question_id": ids["question"], "selected_answer": answer}]},
    )


async def test_full_learning_flow(client):
    teacher = client
    await login_with_role(teacher, "prof", "instructor")
    ids = await build_course(teacher)

    async with new_client() as student:
        await login_with_role(student, "eleve", "student")

        # Contenu réservé aux inscrits
        assert (await student.get(f"/api/lessons/{ids['lesson']}")).status_code == 403
        assert (await student.get(f"/api/questions/quiz/{ids['quiz']}")).status_code == 403

        r = await student.post("/api/enrollments/", json={"course_id": ids["course"]})
        assert r.status_code == 201, r.text
        enrollment_id = r.json()["id"]
        assert (await student.post("/api/enrollments/", json={"course_id": ids["course"]})).status_code == 409

        lesson = await student.get(f"/api/lessons/{ids['lesson']}")
        assert lesson.status_code == 200 and lesson.json()["content"] == "Texte"

        questions = await student.get(f"/api/questions/quiz/{ids['quiz']}")
        assert questions.status_code == 200
        assert len(questions.json()) == 1
        assert "correct_answer" not in questions.json()[0]
        assert "explanation" not in questions.json()[0]

        # Mauvaise réponse : quiz non réussi
        r = await submit(student, ids, enrollment_id, "3")
        assert r.status_code == 200 and r.json()["passed"] is False

        # Leçon terminée : 100 % de progression, mais le cours n'est pas terminé (quiz non réussi)
        r = await student.post(f"/api/progress/lessons/{ids['lesson']}/complete")
        assert r.status_code == 200 and r.json()["progress"] == 100
        mine = (await student.get("/api/enrollments/me")).json()[0]
        assert mine["progress"] == 100 and mine["completed"] is False

        # Bonne réponse : cours terminé et attestation délivrée
        r = await submit(student, ids, enrollment_id, "4")
        assert r.status_code == 200 and r.json()["passed"] is True
        assert r.json()["percentage"] == 100.0

        mine = (await student.get("/api/enrollments/me")).json()[0]
        assert mine["completed"] is True
        assert mine["certificate_issued"] is True
        assert mine["final_score"] == 100.0

        certificates = (await student.get("/api/certificates/me")).json()
        assert len(certificates) == 1
        number = certificates[0]["certificate_number"]

        # Vérification publique, sans compte
        async with new_client() as visitor:
            r = await visitor.get(f"/api/certificates/verify/{number}")
            assert r.status_code == 200
            assert r.json()["valid"] is True and r.json()["holder"] == "eleve"


async def test_quiz_attempts_are_limited(client):
    await login_with_role(client, "prof", "instructor")
    ids = await build_course(client)

    async with new_client() as student:
        await login_with_role(student, "eleve", "student")
        enrollment_id = (await student.post("/api/enrollments/", json={"course_id": ids["course"]})).json()["id"]
        for _ in range(3):  # max_attempts vaut 3 par défaut
            assert (await submit(student, ids, enrollment_id, "3")).status_code == 200
        assert (await submit(student, ids, enrollment_id, "3")).status_code == 409


async def test_draft_course_is_hidden_from_the_public(client):
    await login_with_role(client, "prof", "instructor")
    r = await client.post(
        "/api/courses/",
        json={"title": "Brouillon", "description": "d", "category": "maths", "price": 0},
    )
    course_id = r.json()["id"]

    async with new_client() as visitor:
        assert (await visitor.get(f"/api/courses/{course_id}")).status_code == 404
        assert (await visitor.get("/api/courses/")).json() == []
    # Le formateur, lui, le voit
    assert (await client.get(f"/api/courses/{course_id}")).status_code == 200


async def test_instructor_cannot_edit_another_instructors_course(client):
    await login_with_role(client, "prof", "instructor")
    ids = await build_course(client)

    async with new_client() as other:
        await login_with_role(other, "autre", "instructor")
        r = await other.put(f"/api/courses/{ids['course']}", json={"title": "Piraté"})
        assert r.status_code == 403
        assert (await other.delete(f"/api/courses/{ids['course']}")).status_code == 403
        r = await other.post(
            "/api/modules/",
            json={"title": "X", "description": "d", "course_id": ids["course"], "order": 9},
        )
        assert r.status_code == 403


async def test_paid_course_requires_a_confirmed_payment(client):
    await login_with_role(client, "prof", "instructor")
    ids = await build_course(client, price=10)

    async with new_client() as admin, new_client() as student:
        await login_with_role(admin, "chef", "admin")
        await login_with_role(student, "eleve", "student")

        body = {"course_id": ids["course"]}
        assert (await student.post("/api/enrollments/", json=body)).status_code == 402

        r = await student.post("/api/payments/", json={**body, "method": "card"})
        assert r.status_code == 201, r.text
        payment = r.json()
        assert payment["status"] == "pending" and payment["amount"] == 10.0

        # Un étudiant ne se confirme pas son propre paiement
        assert (await student.post(f"/api/payments/{payment['id']}/confirm")).status_code == 403

        r = await admin.post(f"/api/payments/{payment['id']}/confirm")
        assert r.status_code == 200 and r.json()["status"] == "paid"

        # La confirmation a inscrit l'étudiant
        mine = (await student.get("/api/enrollments/me")).json()
        assert [e["course_id"] for e in mine] == [ids["course"]]

        # Impossible de payer deux fois le même cours
        r = await student.post("/api/payments/", json={**body, "method": "card"})
        assert r.status_code == 409


async def test_client_cannot_choose_the_payment_amount(client):
    await login_with_role(client, "prof", "instructor")
    ids = await build_course(client, price=10)

    async with new_client() as student:
        await login_with_role(student, "eleve", "student")
        r = await student.post(
            "/api/payments/",
            json={"course_id": ids["course"], "method": "card", "amount": 0.01, "user_id": "x"},
        )
        assert r.status_code == 201
        assert r.json()["amount"] == 10.0
