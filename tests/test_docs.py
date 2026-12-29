def test_docs_page_is_available(api_client):
    response = api_client.get("/docs")

    assert response.status_code == 200

def test_schema_shows_health_and_hides_root(api_client):
    response = api_client.get("/schema")

    assert response.status_code == 200
    assert "/health" in response.data["paths"]
    assert "/" not in response.data["paths"] # RootView uses exclude=True
