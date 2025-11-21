from unittest.mock import patch, MagicMock
from server.services.weather_service import WeatherServiceImpl
from proto.weather_pb2 import HistoryResponse


def test_get_history_success():
    service = WeatherServiceImpl()
    context = MagicMock()

    with patch("server.services.weather_service.database.get_latest_records") as mock_db:
        mock_db.return_value = [{
            "city": "Paris",
            "temperature": 12.5,
            "description": "cloudy",
            "humidity": 65,
            "wind_speed": 2.5,
            "timestamp": "2025-11-19T10:00:00Z",
        }]

        response = service.GetHistory(MagicMock(city="Paris", limit=1), context)
        assert isinstance(response, HistoryResponse)
        assert response.records[0].city == "Paris"
        mock_db.assert_called_once()
