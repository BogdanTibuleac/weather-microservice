import grpc
import logging
from server import api_client, database, auth
from weather_pb2 import WeatherResponse
from server.models import WeatherRecord

logger = logging.getLogger(__name__)


class WeatherServiceImpl:
    def GetWeather(self, request, context):
        api_key = request.api_key
        if not auth.validate_api_key(api_key):
            context.abort(grpc.StatusCode.PERMISSION_DENIED, "Invalid API key.")

        try:
            weather = api_client.get_weather_data(request.city)

            # Save valid records only
            record = WeatherRecord(**weather.model_dump())
            database.save_weather(record.model_dump())

            return WeatherResponse(
                city=weather.city,
                temperature=weather.temperature,
                description=weather.description,
                humidity=weather.humidity,
                wind_speed=weather.wind_speed,
            )

        except ValueError as e:
            logger.warning(f"Invalid city lookup: {request.city} ({e})")
            context.abort(grpc.StatusCode.NOT_FOUND, str(e))

        except RuntimeError as e:
            logger.error(f"Weather API/network error for city {request.city}: {e}")
            context.abort(grpc.StatusCode.UNAVAILABLE, str(e))

        except Exception as e:
            logger.exception(f"Unexpected server error for city {request.city}: {e}")
            context.abort(grpc.StatusCode.INTERNAL, f"Internal server error: {e}")
