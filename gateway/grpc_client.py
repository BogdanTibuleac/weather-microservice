from datetime import datetime
from google.protobuf.json_format import MessageToDict
import grpc

from constants import DEFAULT_RECORD_LIMIT
from gateway.core.config import GRPC_API_KEY, GRPC_SERVER_ADDRESS
from gateway.core.exceptions import NotFoundError, ServiceUnavailableError, BadRequestError
from proto import weather_pb2, weather_pb2_grpc
from server.models.weather import WeatherRecord


def fetch_weather(city: str) -> WeatherRecord:
    """Fetch current weather from gRPC server and return a clean Pydantic model."""
    if not city:
        raise BadRequestError("City name is required.")

    try:
        with grpc.insecure_channel(GRPC_SERVER_ADDRESS) as channel:
            stub = weather_pb2_grpc.WeatherServiceStub(channel)
            req = weather_pb2.WeatherRequest(city=city, api_key=GRPC_API_KEY)
            res = stub.GetWeather(req)

            data = MessageToDict(res, preserving_proto_field_name=True)
            return WeatherRecord(**data)

    except grpc.RpcError as e:
        if e.code() == grpc.StatusCode.NOT_FOUND:
            raise NotFoundError(f"City '{city}' not found.")
        raise ServiceUnavailableError(f"Weather service unavailable: {e.details() or str(e)}")


def fetch_history(city: str, limit: int = DEFAULT_RECORD_LIMIT) -> list[WeatherRecord]:
    """Fetch historical weather data as a list of clean Pydantic models."""
    if not city:
        raise BadRequestError("City name is required.")
    if limit <= 0:
        raise BadRequestError("Limit must be greater than zero.")

    try:
        with grpc.insecure_channel(GRPC_SERVER_ADDRESS) as channel:
            stub = weather_pb2_grpc.WeatherServiceStub(channel)
            req = weather_pb2.HistoryRequest(city=city, limit=limit)
            res = stub.GetHistory(req)

            return [
                WeatherRecord(**MessageToDict(record, preserving_proto_field_name=True))
                for record in res.records
            ]

    except grpc.RpcError as e:
        raise ServiceUnavailableError(f"Weather service unavailable: {e.details() or str(e)}")


def fetch_filtered_history(
    city: str, start_time: datetime, end_time: datetime
) -> list[WeatherRecord]:
    """Fetch weather history filtered by a specific time range."""
    if not city:
        raise BadRequestError("City name is required.")
    if not start_time or not end_time:
        raise BadRequestError("Both start_time and end_time are required.")
    if start_time >= end_time:
        raise BadRequestError("start_time must be earlier than end_time.")

    try:
        with grpc.insecure_channel(GRPC_SERVER_ADDRESS) as channel:
            stub = weather_pb2_grpc.WeatherServiceStub(channel)
            req = weather_pb2.FilterRequest(
                city=city,
                start_time=start_time.isoformat(),
                end_time=end_time.isoformat(),
            )
            res = stub.GetFilteredHistory(req)

            records = [
                WeatherRecord(**MessageToDict(record, preserving_proto_field_name=True))
                for record in res.records
            ]
            return records

    except grpc.RpcError as e:
        if e.code() == grpc.StatusCode.NOT_FOUND:
            raise NotFoundError(
                f"No weather records found for city '{city}' in the given range."
            )
        raise ServiceUnavailableError(f"Weather service unavailable: {e.details() or str(e)}")
