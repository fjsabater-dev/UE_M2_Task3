import pytest
from users.models import User

pytestmark = pytest.mark.django_db # Lets every test in this file use the temporary database

USER = {"username": "fran", "email": "fran@example.com", "age": 30}

@pytest.fixture
def user():
    return User.objects.create(**USER)

# CRUD

def test_create_user_returns_201(api_client):
    response = api_client.post("/users", USER, format="json")

    assert response.status_code == 201
    assert User.objects.filter(username="fran").exists()

def test_list_users(api_client, user):
    response = api_client.get("/users")

    assert response.status_code == 200
    assert response.json() == [{"id": user.id, **USER}]

def test_get_user(api_client, user):
    response = api_client.get(f"/users/{user.id}")

    assert response.status_code == 200
    assert response.json()["username"] == "fran"

def test_patch_updates_only_the_given_field(api_client, user):
    response = api_client.patch(f"/users/{user.id}", {"age": 31}, format="json")

    assert response.status_code == 200
    assert response.json() == {"id": user.id, **USER, "age": 31}

def test_delete_user_returns_204(api_client, user):
    response = api_client.delete(f"/users/{user.id}")

    assert response.status_code == 204
    assert not User.objects.filter(id=user.id).exists()

# Errors

def test_unknown_user_returns_404(api_client):
    response = api_client.get("/users/999999")

    assert response.status_code == 404

def test_put_without_all_fields_returns_422(api_client, user):
    response = api_client.put(f"/users/{user.id}", {"age": 31}, format="json")

    assert response.status_code == 422

def test_duplicated_user_returns_409(api_client, user):
    response = api_client.post("/users", USER, format="json")

    assert response.status_code == 409
    assert User.objects.count() == 1

@pytest.mark.parametrize("invalid_field", [ # Runs the same test once per value
    {"age": 500},
    {"age": -1},
    {"email": "not-an-email"},
    {"username": ""},
])
def test_invalid_data_returns_422(api_client, invalid_field):
    response = api_client.post("/users", {**USER, **invalid_field}, format="json")

    assert response.status_code == 422

def test_duplicate_with_invalid_data_returns_422(api_client, user):
    response = api_client.post("/users", {**USER, "age": 500}, format="json")

    assert response.status_code == 422

def test_malformed_json_returns_400(api_client):
    response = api_client.post("/users", '{"username": ', content_type="application/json")

    assert response.status_code == 400
