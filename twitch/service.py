import os
import requests
from twitch.exceptions import TwitchError

TOKEN_URL = "https://id.twitch.tv/oauth2/token" # Twitch API endpoint to get an access token
API_URL = "https://api.twitch.tv/helix"
TIMEOUT = 10 # seconds
BATCH_SIZE = 100 # Maximum streamers Twitch accepts per request

_access_token = None # Store the access token in memory to avoid requesting it multiple times

def get_access_token():
    global _access_token
    if _access_token is not None:
        return _access_token

    client_id = os.getenv("TWITCH_CLIENT_ID")
    client_secret = os.getenv("TWITCH_CLIENT_SECRET")

    if not client_id or not client_secret:
        raise TwitchError(status_code=500, detail="Twitch API credentials are not configured")

    try:
        response = requests.post(
            TOKEN_URL,
            data={
                "client_id": client_id,
                "client_secret": client_secret,
                "grant_type": "client_credentials"
            },
            timeout=TIMEOUT
        )
    except requests.exceptions.Timeout:
        raise TwitchError(status_code=504, detail="Twitch API request timed out")
    except requests.exceptions.RequestException:
        raise TwitchError(status_code=502, detail="Twitch API request failed")

    if response.status_code != 200:
        raise TwitchError(status_code=502, detail="Failed to get access token from Twitch API")

    _access_token = response.json().get("access_token")
    return _access_token

def twitch_get(endpoint: str, params: dict, retry: bool = True):
    global _access_token
    headers = {
        "Authorization": f"Bearer {get_access_token()}",
        "Client-Id": os.getenv("TWITCH_CLIENT_ID"),
    }

    try:
        response = requests.get(f"{API_URL}/{endpoint}", headers=headers, params=params, timeout=TIMEOUT)
    except requests.exceptions.Timeout:
        raise TwitchError(status_code=504, detail="Twitch API request timed out")
    except requests.exceptions.RequestException:
        raise TwitchError(status_code=502, detail="Twitch API request failed")

    if response.status_code == 401 and retry: # If the access token is invalid, get a new one and retry
        _access_token = None
        return twitch_get(endpoint, params, retry=False)

    if response.status_code == 400: # Name with an invalid format, so it cannot exist
        return []

    if response.status_code != 200:
        raise TwitchError(status_code=502, detail="Unexpected response from Twitch API")
    return response.json()["data"]

def get_streamers(logins: list):
    result = []
    for start in range(0, len(logins), BATCH_SIZE):
        users = twitch_get("users", {"login": logins[start:start + BATCH_SIZE]}) # One request for many streamers
        if not users:
            continue

        streams = twitch_get("streams", {"user_id": [user["id"] for user in users], "first": BATCH_SIZE})
        streams_by_user = {stream["user_id"]: stream for stream in streams} # Only live streamers appear here

        for user in users:
            stream = streams_by_user.get(user["id"])
            result.append({
                "login": user["login"],
                "display_name": user["display_name"],
                "is_live": stream is not None,
                "stream": {
                    "title": stream["title"],
                    "game_name": stream["game_name"],
                    "viewer_count": stream["viewer_count"],
                } if stream else None,
            })
    return result

def get_streamer(login: str):
    streamers = get_streamers([login])
    if not streamers:
        raise TwitchError(status_code=404, detail="Streamer not found on Twitch")
    return streamers[0]

def get_game(name: str):
    games = twitch_get("games", {"name": name})
    if not games:
        raise TwitchError(status_code=404, detail="Game not found on Twitch")
    return {"id": games[0]["id"], "name": games[0]["name"]}
