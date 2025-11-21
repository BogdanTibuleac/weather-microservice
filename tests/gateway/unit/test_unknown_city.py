from fastapi.testclient import TestClient
from gateway.app import app

client = TestClient(app)

def test_unknown_city_response():
    response = client.get("/weather/BosanciCity")
    assert response.status_code in [404, 400]