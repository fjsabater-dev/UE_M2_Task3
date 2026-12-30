import pytest
from rest_framework.test import APIClient

STREAMERS = {
    "ibai": {"id": "1", "login": "ibai", "display_name": "Ibai"},
    "auronplay": {"id": "2", "login": "auronplay", "display_name": "auronplay"},
}
LIVE_STREAMS = [{"user_id": "1", "title": "Test stream", "game_name": "Just Chatting", "viewer_count": 100}]
GAMES = {"minecraft": {"id": "10", "name": "Minecraft"}}

def fake_twitch_get(endpoint, params):
    if endpoint == "users":
        return [STREAMERS[login.lower()] for login in params["login"] if login.lower() in STREAMERS]
    if endpoint == "streams":
        return [stream for stream in LIVE_STREAMS if stream["user_id"] in params["user_id"]]
    game = GAMES.get(params["name"].lower())
    return [game] if game else []

@pytest.fixture(autouse=True)
def fake_twitch(monkeypatch):
    monkeypatch.setattr("twitch.service.twitch_get", fake_twitch_get) # Tests never call the real Twitch API

@pytest.fixture
def api_client():
    return APIClient() # DRF equivalent of FastAPI's TestClient
