import logging

import grpc

from proto.weather_pb2 import HistoryRecord, HistoryResponse, WeatherResponse
from server.api import api_client
from server.core import database
from server.models.weather import WeatherRecord
from server.services.auth_service import validate_api_key
logger = logging.getLogger(__name__)


class WeatherServiceImpl:
    def GetWeather(self, request, context):
        api_key = request.api_key
        if not validate_api_key(api_key):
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
                timestamp=record.timestamp.isoformat()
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

    def GetHistory(self, request, context):
        """Return recent weather records for a given city."""
        try:
            records = database.get_latest_records(city=request.city, limit=request.limit)

            history = [
                HistoryRecord(
                    city=record["city"],
                    temperature=record["temperature"],
                    description=record["description"],
                    humidity=record["humidity"],
                    wind_speed=record["wind_speed"],
                    timestamp=str(record["timestamp"]),
                )
                for record in records
            ]

            logger.info(f"Returned {len(history)} records for city={request.city}")
            return HistoryResponse(records=history)

        except Exception as e:
            logger.exception(f"Error fetching history for {request.city}: {e}")
            context.abort(grpc.StatusCode.INTERNAL, f"Database error: {e}")

