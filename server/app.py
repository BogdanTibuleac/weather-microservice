from concurrent import futures
import grpc
import weather_pb2_grpc
from weather_service import WeatherServiceImpl


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    weather_pb2_grpc.add_WeatherServiceServicer_to_server(
        WeatherServiceImpl(), server
    )
    server.add_insecure_port("[::]:50051")
    print("Weather gRPC server running on port 50051")
    server.start()
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
