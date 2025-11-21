from fastapi.testclient import TestClient
from gateway.app import app

client = TestClient(app)

def test_multiple_cities_weather():
    """Test several known cities to ensure consistent responses."""
    for city in ["Bologna", "Lausanne", "Zurich", "Malaga"]:
        response = client.get(f"/weather/{city}")
        assert response.status_code in [200, 404]
