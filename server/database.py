import logging
import os
from datetime import datetime
from typing import Optional

from pymongo import MongoClient

from constants import DEFAULT_RECORD_LIMIT
from server.models import WeatherRecord

logger = logging.getLogger(__name__)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://weather_grpc_mongo:27017/")
DB_NAME = os.getenv("MONGO_DB", "weather_db")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db["weather_data"]


def save_weather(data: dict) -> None:
    """Validate and insert a weather record into MongoDB."""
    try:
        record = WeatherRecord(**data)
        result = collection.insert_one(record.model_dump())
        logger.info(f"Inserted weather record for {record.city} (ID: {result.inserted_id})")
    except Exception as e:
        logger.exception(f"Failed to save weather record: {e}")


def get_latest_records(city: Optional[str] = None, limit: int = DEFAULT_RECORD_LIMIT) -> list[dict]:
    """Fetch the most recent weather records, optionally filtered by city."""
    try:
        query = {"city": city} if city else {}
        docs = list(collection.find(query, {"_id": 0}).sort("timestamp", -1).limit(limit))
        logger.info(f"Fetched {len(docs)} records for city={city or 'ALL'}")
        return docs
    except Exception as e:
        logger.exception(f"Error fetching weather records: {e}")
        return []
