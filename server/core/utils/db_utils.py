from pymongo import MongoClient

from .config_utils import get_env_var


def get_mongo_client() -> MongoClient:
    """Return a configured MongoClient using environment variables."""
    uri = get_env_var("MONGO_URI", "mongodb://weather_grpc_mongo:27017/")
    return MongoClient(uri)
