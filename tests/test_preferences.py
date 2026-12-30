import pytest
from users.models import Preference, User

pytestmark = pytest.mark.django_db # Lets every test in this file use the temporary database

STREAMER = {"type": "streamer", "name": "ibai"}

@pytest.fixture
def user():
    return User.objects.create(username="fran", email="fran@example.com", age=30)

@pytest.fixture
def other_user():
    return User.objects.create(username="ana", email="ana@example.com", age=25)

def test_create_preference_returns_201(api_client, user):
    response = api_client.post(f"/users/{user.id}/preferences", STREAMER, format="json")

    assert response.status_code == 201
    assert user.preferences.count() == 1

def test_list_only_shows_preferences_of_the_user(api_client, user, other_user):
    preference = user.preferences.create(**STREAMER)
    other_user.preferences.create(type="game", name="Minecraft")

    response = api_client.get(f"/users/{user.id}/preferences")

    assert response.status_code == 200
    assert response.json() == [{"id": preference.id, **STREAMER}]

def test_unknown_user_returns_404(api_client):
    response = api_client.get("/users/999999/preferences")

    assert response.status_code == 404

def test_duplicated_preference_returns_409(api_client, user):
    user.preferences.create(**STREAMER)

    response = api_client.post(f"/users/{user.id}/preferences", STREAMER, format="json")

    assert response.status_code == 409
    assert user.preferences.count() == 1

def test_two_users_can_have_the_same_preference(api_client, user, other_user):
    other_user.preferences.create(**STREAMER)

    response = api_client.post(f"/users/{user.id}/preferences", STREAMER, format="json")

    assert response.status_code == 201

@pytest.mark.parametrize("invalid_field", [{"type": "movie"}, {"name": ""}])
def test_invalid_data_returns_422(api_client, user, invalid_field):
    response = api_client.post(f"/users/{user.id}/preferences", {**STREAMER, **invalid_field}, format="json")

    assert response.status_code == 422

def test_delete_preference_returns_204(api_client, user):
    preference = user.preferences.create(**STREAMER)

    response = api_client.delete(f"/users/{user.id}/preferences/{preference.id}")

    assert response.status_code == 204
    assert user.preferences.count() == 0

def test_cannot_delete_preference_of_another_user(api_client, user, other_user):
    preference = other_user.preferences.create(**STREAMER)

    response = api_client.delete(f"/users/{user.id}/preferences/{preference.id}")

    assert response.status_code == 404
    assert other_user.preferences.count() == 1

def test_deleting_user_deletes_its_preferences(api_client, user):
    user.preferences.create(**STREAMER)

    api_client.delete(f"/users/{user.id}")

    assert Preference.objects.count() == 0
