from fastapi.testclient import TestClient
from gateway.app import app

client = TestClient(app)

def test_get_weather():
    response = client.get("/weather/London")
    assert response.status_code in [200, 404]
    if response.status_code == 200:
        data = response.json()
        assert "city" in data
        assert "temperature" in data


def test_get_weather_history():
    response = client.get("/weather/history/London")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    if data:
        record = data[0]
        assert "city" in record
        assert "temperature" in record
        assert "timestamp" in record


def test_get_weather_filter_with_params():
    params = {
        "start_time": "2025-11-20T00:00:00Z",
        "end_time": "2025-11-21T00:00:00Z"
    }
    response = client.get("/weather/filter/London", params=params)
    assert response.status_code in [200, 400]
    if response.status_code == 200:
        data = response.json()
        assert isinstance(data, list)
        for r in data:
            assert "city" in r
            assert "temperature" in r
