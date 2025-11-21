import grpc
from unittest.mock import patch, MagicMock
from server.services.weather_service import WeatherServiceImpl
from server.models.weather import WeatherRecord
from proto.weather_pb2 import WeatherResponse


def test_get_weather_success():
    service = WeatherServiceImpl()
    context = MagicMock()

    with patch("server.services.weather_service.api_client.get_weather_data") as mock_api, \
         patch("server.services.weather_service.database.save_weather") as mock_save, \
         patch("server.services.weather_service.validate_api_key", return_value=True):

        mock_api.return_value = WeatherRecord(
            city="London",
            temperature=10.5,
            description="clear",
            humidity=70,
            wind_speed=3.2,
        )

        response = service.GetWeather(MagicMock(city="London", api_key="valid"), context)
        assert isinstance(response, WeatherResponse)
        assert response.city == "London"
        mock_save.assert_called_once()


def test_get_weather_invalid_key():
    service = WeatherServiceImpl()
    context = MagicMock()

    with patch("server.services.weather_service.validate_api_key", return_value=False):
        service.GetWeather(MagicMock(city="London", api_key="invalid"), context)
        context.abort.assert_called_once_with(
            grpc.StatusCode.PERMISSION_DENIED, "Invalid API key."
        )
