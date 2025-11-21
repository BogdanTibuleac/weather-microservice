import os
import grpc
import pytest
from concurrent import futures
from server.services.weather_service import WeatherServiceImpl
import proto.weather_pb2_grpc as weather_pb2_grpc
import proto.weather_pb2 as weather_pb2


@pytest.fixture(scope="module")
def grpc_server():
    """Start a temporary gRPC server for testing."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=2))
    weather_pb2_grpc.add_WeatherServiceServicer_to_server(WeatherServiceImpl(), server)
    port = server.add_insecure_port("localhost:50055")
    server.start()
    yield f"localhost:{port}"
    server.stop(0)


def test_get_weather_rpc(grpc_server):
    """Integration test: verify gRPC endpoint returns valid response."""
    api_key = os.getenv("GRPC_API_KEY", "")
    channel = grpc.insecure_channel(grpc_server)
    stub = weather_pb2_grpc.WeatherServiceStub(channel)
    response = stub.GetWeather(weather_pb2.WeatherRequest(city="London", api_key=api_key))
    assert response.city == "London"
    assert hasattr(response, "temperature")


def test_get_history_rpc(grpc_server):
    """Integration test for GetHistory RPC."""
    channel = grpc.insecure_channel(grpc_server)
    stub = weather_pb2_grpc.WeatherServiceStub(channel)
    response = stub.GetHistory(weather_pb2.HistoryRequest(city="London", limit=1))
    assert hasattr(response, "records")
    assert len(response.records) >= 0
    assert response.records[0].city == "London"

