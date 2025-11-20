import os

GRPC_SERVER_ADDRESS = os.getenv("GRPC_SERVER_ADDRESS", "weather_server:50051")
GRPC_API_KEY = os.getenv("GRPC_API_KEY", "supersecretkey")
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")
