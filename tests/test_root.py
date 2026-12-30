def test_root_returns_api_info(api_client):
    response = api_client.get("/")

    assert response.status_code == 200
    assert response.json()["name"] == "Twitch Preferences API"
    assert response.json()["documentation"] == "/docs"
