from httpx import ASGITransport, AsyncClient

from app.core.database import users_collection
from app.main import app
from tests.helpers import make_admin, register_and_login


async def test_register_forces_student_role(client, valid_user):
    # Le client tente de s'attribuer le rôle admin
    r = await client.post("/api/auth/register", json={**valid_user, "role": "admin"})
    assert r.status_code == 201
    user = await users_collection.find_one({"email": valid_user["email"]})
    assert user["role"] == "student"
    assert user["roles"] == ["student"]


async def test_register_duplicate_email(client, valid_user):
    assert (await client.post("/api/auth/register", json=valid_user)).status_code == 201
    r = await client.post("/api/auth/register", json={**valid_user, "username": "autre"})
    assert r.status_code == 409


async def test_register_email_case_insensitive(client, valid_user):
    await client.post("/api/auth/register", json=valid_user)
    r = await client.post(
        "/api/auth/register",
        json={**valid_user, "username": "autre", "email": valid_user["email"].upper()},
    )
    assert r.status_code == 409


async def test_weak_password_rejected_and_not_echoed(client, valid_user):
    r = await client.post("/api/auth/register", json={**valid_user, "password": "weakpass"})
    assert r.status_code == 422
    assert "weakpass" not in r.text  # la réponse ne renvoie pas le mot de passe saisi


async def test_login_sets_cookies_and_hides_tokens(client, valid_user):
    await client.post("/api/auth/register", json=valid_user)
    r = await client.post(
        "/api/auth/login",
        json={"email": valid_user["email"], "password": valid_user["password"]},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["user"]["email"] == valid_user["email"]
    assert "tokens" not in body
    assert "refresh_token" not in r.text and "access_token" not in r.text
    assert client.cookies.get("access_token")
    assert client.cookies.get("refresh_token")
    assert r.headers["cache-control"] == "no-store"


async def test_login_wrong_password(client, valid_user):
    await client.post("/api/auth/register", json=valid_user)
    r = await client.post(
        "/api/auth/login", json={"email": valid_user["email"], "password": "Wrong!Pass1"}
    )
    assert r.status_code == 401


async def test_login_unknown_email_same_error(client):
    r = await client.post(
        "/api/auth/login", json={"email": "nobody@example.com", "password": "Wrong!Pass1"}
    )
    assert r.status_code == 401
    assert r.json()["detail"] == "Invalid credentials"


async def test_login_blocked_after_repeated_failures(client, valid_user):
    await client.post("/api/auth/register", json=valid_user)
    payload = {"email": valid_user["email"], "password": "Wrong!Pass1"}
    for _ in range(5):
        assert (await client.post("/api/auth/login", json=payload)).status_code == 401
    # Même avec le bon mot de passe, le compte est bloqué
    r = await client.post(
        "/api/auth/login",
        json={"email": valid_user["email"], "password": valid_user["password"]},
    )
    assert r.status_code == 429


async def test_deactivated_user_cannot_login(client, valid_user):
    await client.post("/api/auth/register", json=valid_user)
    await users_collection.update_one({"email": valid_user["email"]}, {"$set": {"active": False}})
    r = await client.post(
        "/api/auth/login",
        json={"email": valid_user["email"], "password": valid_user["password"]},
    )
    assert r.status_code == 403


async def test_me_requires_authentication(client):
    assert (await client.get("/api/auth/me")).status_code == 401


async def test_session_anonymous_returns_null(client):
    r = await client.get("/api/auth/session")
    assert r.status_code == 200
    assert r.json()["user"] is None


async def test_session_returns_user_after_login(client, valid_user):
    await register_and_login(client, valid_user)
    r = await client.get("/api/auth/session")
    assert r.status_code == 200
    assert r.json()["user"]["username"] == valid_user["username"]


async def test_refresh_rotates_the_refresh_token(client, valid_user):
    await register_and_login(client, valid_user)
    before = client.cookies.get("refresh_token")
    r = await client.post("/api/auth/refresh")
    assert r.status_code == 200
    assert client.cookies.get("refresh_token") != before
    assert "refresh_token" not in r.text


async def test_logout_revokes_the_session_server_side(client, valid_user):
    await register_and_login(client, valid_user)
    stolen_access_token = client.cookies.get("access_token")

    assert (await client.post("/api/auth/logout")).status_code == 200

    # Un token copié avant la déconnexion ne fonctionne plus
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        cookies={"access_token": stolen_access_token},
    ) as other:
        assert (await other.get("/api/auth/me")).status_code == 401


async def test_logout_never_fails_without_cookies(client):
    assert (await client.post("/api/auth/logout")).status_code == 200


async def test_change_password_revokes_other_sessions(client, valid_user):
    await register_and_login(client, valid_user)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as other:
        await other.post(
            "/api/auth/login",
            json={"email": valid_user["email"], "password": valid_user["password"]},
        )
        assert (await other.get("/api/auth/me")).status_code == 200

        r = await client.put(
            "/api/auth/change-password",
            json={"old_password": valid_user["password"], "new_password": "N3w!Passw0rd"},
        )
        assert r.status_code == 200

        # La session courante reste ouverte, l'autre appareil est déconnecté
        assert (await client.get("/api/auth/me")).status_code == 200
        assert (await other.get("/api/auth/me")).status_code == 401


async def test_promoted_user_is_admin_after_refresh(client, valid_user):
    await register_and_login(client, valid_user)
    await make_admin(valid_user["email"])
    assert (await client.post("/api/auth/refresh")).status_code == 200
    assert (await client.get("/api/users/")).status_code == 200
