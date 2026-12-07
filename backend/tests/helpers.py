from httpx import AsyncClient

from app.core.database import users_collection

VALID_USER = {
    "username": "alice",
    "email": "alice@example.com",
    "password": "Str0ng!Pass",
}


async def register_and_login(client: AsyncClient, user: dict | None = None) -> dict:
    user = user or VALID_USER
    r = await client.post("/api/auth/register", json=user)
    assert r.status_code == 201, r.text
    r = await client.post(
        "/api/auth/login", json={"email": user["email"], "password": user["password"]}
    )
    assert r.status_code == 200, r.text
    return r.json()["user"]


async def make_admin(email: str) -> None:
    await users_collection.update_one(
        {"email": email}, {"$set": {"role": "admin", "roles": ["admin"]}}
    )
