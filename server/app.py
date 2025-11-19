from concurrent import futures
import logging

import grpc

from constants import GRPC_MAX_WORKERS
from proto import weather_pb2_grpc
from server.core.log_config import setup_logging
from server.services.weather_service import WeatherServiceImpl

# === Initialize logging once ===
setup_logging()
logger = logging.getLogger("weather_grpc_server")


def serve():
    """Start the gRPC Weather server."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=GRPC_MAX_WORKERS ))
    weather_pb2_grpc.add_WeatherServiceServicer_to_server(
        WeatherServiceImpl(), server
    )
    server.add_insecure_port("[::]:50051")

    logger.info("Weather gRPC server starting on port 50051...")
    try:
        server.start()
        logger.info("Weather gRPC server is running.")
        server.wait_for_termination()
    except KeyboardInterrupt:
        logger.warning("Weather gRPC server stopped manually.")
    except Exception:
        logger.exception("Unexpected error in gRPC server.")
    finally:
        logger.info("Weather gRPC server shut down.")


if __name__ == "__main__":
    serve()
