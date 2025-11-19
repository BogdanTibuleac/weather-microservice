import logging

import grpc

from proto.weather_pb2 import HistoryRecord, HistoryResponse, WeatherResponse
from server import api_client, auth, database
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
                timestamp=record.timestamp.isoformat()  # include timestamp if added to proto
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
            # fetch the latest records from MongoDB
            records = database.get_latest_records(limit=request.limit or 10)

            # optionally filter by city
            city_records = [
                record for record in records if record.get("city", "").lower() == request.city.lower()
            ]

            history = [
                HistoryRecord(
                    city=r["city"],
                    temperature=r["temperature"],
                    description=r["description"],
                    humidity=r["humidity"],
                    wind_speed=r["wind_speed"],
                    timestamp=str(r["timestamp"]),
                )
                for r in city_records
            ]

            logger.info(f"Returned {len(history)} records for city={request.city}")
            return HistoryResponse(records=history)

        except Exception as e:
            logger.exception(f"Error fetching history for {request.city}: {e}")
            context.abort(grpc.StatusCode.INTERNAL, f"Database error: {e}")
