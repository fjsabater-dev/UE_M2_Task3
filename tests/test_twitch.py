import pytest
import requests
from twitch import service
from twitch.exceptions import TwitchError
from users.models import User

@pytest.fixture
def user(db): # db: access to the temporary database
    return User.objects.create(username="fran", email="fran@example.com", age=30)

# Streamers and games

def test_live_streamer_includes_stream(api_client):
    response = api_client.get("/twitch/streamers/ibai")

    assert response.status_code == 200
    assert response.json()["is_live"] is True
    assert response.json()["stream"]["title"] == "Test stream"

def test_offline_streamer_has_no_stream(api_client):
    response = api_client.get("/twitch/streamers/auronplay")

    assert response.status_code == 200
    assert response.json()["is_live"] is False
    assert response.json()["stream"] is None

def test_get_game(api_client):
    response = api_client.get("/twitch/games/minecraft")

    assert response.status_code == 200
    assert response.json() == {"id": "10", "name": "Minecraft"}

@pytest.mark.parametrize("url", ["/twitch/streamers/unknown", "/twitch/games/unknown"])
def test_unknown_streamer_or_game_returns_404(api_client, url):
    response = api_client.get(url)

    assert response.status_code == 404

# Preferences checked against Twitch

def test_preference_is_saved_with_official_name(api_client, user):
    response = api_client.post(f"/users/{user.id}/preferences", {"type": "streamer", "name": "IBAI"}, format="json")

    assert response.status_code == 201
    assert response.json()["name"] == "ibai"

def test_preference_unknown_on_twitch_is_not_saved(api_client, user):
    response = api_client.post(f"/users/{user.id}/preferences", {"type": "streamer", "name": "unknown"}, format="json")

    assert response.status_code == 404
    assert user.preferences.count() == 0

def test_user_streamers_ignores_games(api_client, user):
    user.preferences.create(type="streamer", name="ibai")
    user.preferences.create(type="streamer", name="auronplay")
    user.preferences.create(type="game", name="Minecraft")

    response = api_client.get(f"/users/{user.id}/streamers")

    assert response.status_code == 200
    assert [streamer["login"] for streamer in response.json()] == ["ibai", "auronplay"]

def test_user_without_streamers_returns_empty_list(api_client, user):
    response = api_client.get(f"/users/{user.id}/streamers")

    assert response.status_code == 200
    assert response.json() == []

# Twitch errors

def test_missing_credentials_returns_500(monkeypatch):
    monkeypatch.setattr(service, "_access_token", None)
    monkeypatch.delenv("TWITCH_CLIENT_ID", raising=False)

    with pytest.raises(TwitchError) as error: # The test passes only if this error is raised
        service.get_access_token()

    assert error.value.status_code == 500

def test_twitch_timeout_returns_504(monkeypatch):
    def timeout(*args, **kwargs):
        raise requests.exceptions.Timeout

    monkeypatch.setattr(service, "_access_token", None)
    monkeypatch.setenv("TWITCH_CLIENT_ID", "test")
    monkeypatch.setenv("TWITCH_CLIENT_SECRET", "test")
    monkeypatch.setattr(service.requests, "post", timeout)

    with pytest.raises(TwitchError) as error:
        service.get_access_token()

    assert error.value.status_code == 504
