from tests.helpers import register_and_login


async def test_health(client):
    r = await client.get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "mongo": True, "redis": True}


async def test_catalog_is_public(client):
    assert (await client.get("/api/courses/")).status_code == 200


async def test_anonymous_cannot_list_users(client):
    assert (await client.get("/api/users/")).status_code == 401


async def test_student_cannot_create_course(client, valid_user):
    await register_and_login(client, valid_user)
    r = await client.post(
        "/api/courses/",
        json={"title": "T", "description": "D", "category": "maths", "price": 0},
    )
    assert r.status_code == 403


async def test_student_cannot_promote_himself(client, valid_user):
    user = await register_and_login(client, valid_user)
    r = await client.patch(f"/api/users/{user['id']}/role/admin")
    assert r.status_code == 403


async def test_student_cannot_change_role_through_profile_update(client, valid_user):
    user = await register_and_login(client, valid_user)
    r = await client.put(f"/api/users/{user['id']}", json={"role": "admin", "active": True})
    # Le champ role est ignoré par UserProfileUpdate : aucune promotion
    me = await client.get("/api/auth/me")
    assert me.json()["user"]["role"] == "student"
    assert r.status_code in (200, 422)


async def test_student_cannot_read_other_user(client, valid_user):
    await register_and_login(client, valid_user)
    r = await client.get("/api/users/64b000000000000000000000")
    assert r.status_code == 403
