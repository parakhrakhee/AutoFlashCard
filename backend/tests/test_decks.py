from tests.conftest import login, register


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_user_can_create_and_retrieve_own_deck(client):
    register(client, "owner@example.com")
    token = login(client, "owner@example.com")
    created = client.post(
        "/api/v1/decks",
        json={"title": "Biology 101", "description": "Cell structure"},
        headers=auth(token),
    )
    assert created.status_code == 201, created.text
    deck = created.json()
    fetched = client.get(f"/api/v1/decks/{deck['id']}", headers=auth(token))
    assert fetched.status_code == 200
    assert fetched.json()["title"] == "Biology 101"


def test_another_user_cannot_access_deck(client):
    register(client, "owner@example.com")
    owner_token = login(client, "owner@example.com")
    created = client.post(
        "/api/v1/decks", json={"title": "Private deck"}, headers=auth(owner_token)
    )
    deck_id = created.json()["id"]

    register(client, "other@example.com")
    other_token = login(client, "other@example.com")
    response = client.get(f"/api/v1/decks/{deck_id}", headers=auth(other_token))
    assert response.status_code == 404


def test_decks_require_authentication(client):
    response = client.post("/api/v1/decks", json={"title": "No auth"})
    assert response.status_code == 401
