from google.protobuf.json_format import MessageToDict
import grpc

from constants import DEFAULT_RECORD_LIMIT
from gateway.core.config import GRPC_API_KEY, GRPC_SERVER_ADDRESS
from gateway.core.exceptions import NotFoundError, ServiceUnavailableError
from proto import weather_pb2, weather_pb2_grpc
from server.models.weather import WeatherRecord


def fetch_weather(city: str) -> WeatherRecord:
    """Fetch current weather from gRPC server and return a clean Pydantic model."""
    try:
        with grpc.insecure_channel(GRPC_SERVER_ADDRESS) as channel:
            stub = weather_pb2_grpc.WeatherServiceStub(channel)
            req = weather_pb2.WeatherRequest(city=city, api_key=GRPC_API_KEY)
            res = stub.GetWeather(req)

            # Convert to dict, then instantiate WeatherRecord
            data = MessageToDict(res, preserving_proto_field_name=True)
            return WeatherRecord(**data)

    except grpc.RpcError as e:
        if e.code() == grpc.StatusCode.NOT_FOUND:
            raise NotFoundError(f"City '{city}' not found.")
        raise ServiceUnavailableError(f"gRPC error: {e.details() or str(e)}")


def fetch_history(city: str, limit: int = DEFAULT_RECORD_LIMIT) -> list[WeatherRecord]:
    """Fetch historical weather data as a list of clean Pydantic models."""
    try:
        with grpc.insecure_channel(GRPC_SERVER_ADDRESS) as channel:
            stub = weather_pb2_grpc.WeatherServiceStub(channel)
            req = weather_pb2.HistoryRequest(city=city, limit=limit)
            res = stub.GetHistory(req)

            records = [
                WeatherRecord(**MessageToDict(record, preserving_proto_field_name=True))
                for record in res.records
            ]

            return records

    except grpc.RpcError as e:
        raise ServiceUnavailableError(f"gRPC error: {e.details() or str(e)}")
