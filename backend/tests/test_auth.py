from tests.conftest import login, register


def test_user_can_register_and_login(client):
    user = register(client, "learner@example.com")
    assert user["email"] == "learner@example.com"
    assert "hashed_password" not in user
    token = login(client, "learner@example.com")
    assert isinstance(token, str) and len(token) > 20


def test_duplicate_email_is_rejected(client):
    register(client, "duplicate@example.com")
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "duplicate@example.com", "password": "strong-password-123"},
    )
    assert response.status_code == 409


def test_invalid_password_cannot_login(client):
    register(client, "learner@example.com")
    response = client.post(
        "/api/v1/auth/login", data={"username": "learner@example.com", "password": "wrong"}
    )
    assert response.status_code == 401
