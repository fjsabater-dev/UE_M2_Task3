import pytest
from rest_framework.test import APIClient

@pytest.fixture
def api_client():
    return APIClient() # DRF equivalent of FastAPI's TestClient
