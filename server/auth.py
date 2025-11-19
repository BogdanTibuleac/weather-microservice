import os


def validate_api_key(key: str) -> bool:
    """
    Validate the provided gRPC API key against the expected one from .env.
    """
    expected_key = os.getenv("GRPC_API_KEY", "supersecretkey")
    return key == expected_key
