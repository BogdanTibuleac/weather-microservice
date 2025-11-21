from datetime import datetime
from unittest.mock import patch, MagicMock
from server.services.weather_service import WeatherServiceImpl
from proto.weather_pb2 import FilterResponse


def test_get_filtered_history_success():
    service = WeatherServiceImpl()
    context = MagicMock()

    with patch("server.services.weather_service.database.get_all_records") as mock_db, \
         patch("server.services.weather_service.to_naive_utc_from_iso") as mock_time:

        mock_time.side_effect = lambda iso: datetime.utcnow()
        mock_db.return_value = [{
            "city": "Rome",
            "temperature": 14.3,
            "description": "broken clouds",
            "humidity": 75,
            "wind_speed": 3.6,
            "timestamp": "2025-11-19T10:00:00Z",
        }]

        request = MagicMock(
            city="Rome",
            start_time="2025-11-19T00:00:00Z",
            end_time="2025-11-20T00:00:00Z"
        )

        response = service.GetFilteredHistory(request, context)
        assert isinstance(response, FilterResponse)
        assert len(response.records) == 1
