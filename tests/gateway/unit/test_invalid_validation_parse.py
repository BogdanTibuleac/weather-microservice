from fastapi.testclient import TestClient
from gateway.app import app

client = TestClient(app)

def test_invalid_datetime_query_params():
    response = client.get("/weather/filter/London?start_time=not_a_date&end_time=invalid")
    assert response.status_code == 422