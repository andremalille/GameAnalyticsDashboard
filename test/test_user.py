import pytest
from sqlalchemy import select
from app.models.user import User
from app.core.security import password_hash


@pytest.mark.asyncio
async def test_register(client, db_session):
    """
    Test user registration
    """
    payload = {
        "username": "new_admin",
        "email": "admin@admin.test",
        "password": "secret_password123",
    }

    response = await client.post("/api/register", json=payload)
    assert response.status_code == 201
    query = select(User).where(User.username == "new_admin")
    res = await db_session.execute(query)
    user = res.scalar_one_or_none()
    assert user is not None
    assert user.email == "admin@admin.test"
    assert user.hashed_password != "secret_password123"


@pytest.mark.asyncio
async def test_login(client, db_session):
    """
    Test the login and getting Bearer token
    """
    test_user = User(
        username="admin",
        email="admin@admin.test",
        hashed_password=password_hash.hash("secret_password123"),
    )
    db_session.add(test_user)
    await db_session.commit()

    form_data = {"username": "admin", "password": "secret_password123"}

    response = await client.post("/api/token", data=form_data)
    assert response.status_code == 200

    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

    form_data = {"username": "admin", "password": "wrong_password"}

    response = await client.post("/api/token", data=form_data)
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"


@pytest.mark.asyncio
async def test_get_current_user_profile(client, db_session):
    """
    Test getting user info
    """
    user_in_db = User(
        username="test_admin",
        email="admin@admin.test",
        hashed_password=password_hash.hash("password"),
    )
    db_session.add(user_in_db)
    await db_session.commit()

    response = await client.get("/api/users/me")
    assert response.status_code == 200

    data = response.json()
    assert data is not None
    assert data["username"] == "test_admin"
    assert data["email"] == "admin@admin.test"


@pytest.mark.asyncio
async def test_change_password(client, db_session):
    """
    Test changing password
    """
    user_in_db = User(
        username="test_admin",
        email="admin@admin.test",
        hashed_password=password_hash.hash("old_password_123"),
    )
    db_session.add(user_in_db)
    await db_session.commit()

    password_payload = {
        "old_password": "old_password_123",
        "new_password": "new_password_321",
    }

    response = await client.put("/api/users/me/change-password", json=password_payload)
    assert response.status_code == 204

    res = await db_session.execute(select(User).where(User.username == "test_admin"))
    updated_user = res.scalar_one()

    assert (
        password_hash.verify("old_password_123", updated_user.hashed_password) is False
    )
    assert (
        password_hash.verify("new_password_321", updated_user.hashed_password) is True
    )

    password_payload = {
        "old_password": "wrong_old_password",
        "new_password": "new_password",
    }

    response = await client.put("/api/users/me/change-password", json=password_payload)
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"
