from datetime import timezone
import logging
from typing import Optional

from constants import DEFAULT_RECORD_LIMIT
from server.core.utils.config_utils import get_env_var
from server.core.utils.db_utils import get_mongo_client
from server.core.utils.time_utils import local_now, normalize_and_validate_range
from server.models.weather import WeatherRecord

logger = logging.getLogger(__name__)

# ─── Database Setup ───────────────────────────────────────────────────────────
client = get_mongo_client()
db = client[get_env_var("MONGO_DB", "weather_db")]
collection = db["weather_data"]


# ─── Core Logic ───────────────────────────────────────────────────────────────
def save_weather(data: dict) -> None:
    """Validate and insert a weather record into MongoDB."""
    try:
        record = WeatherRecord(**data)
        record.timestamp = local_now()
        result = collection.insert_one(record.model_dump())
        logger.info(
            f"Inserted weather record for {record.city} (ID: {result.inserted_id})"
        )
    except Exception:
        logger.exception("Failed to save weather record")


def get_latest_records(
    city: Optional[str] = None, limit: int = DEFAULT_RECORD_LIMIT
) -> list[dict]:
    """Fetch the most recent weather records, optionally filtered by city."""
    try:
        query = {"city": city} if city else {}
        docs = list(
            collection.find(query, {"_id": 0}).sort("timestamp", -1).limit(limit)
        )
        logger.info(f"Fetched {len(docs)} records for city={city or 'ALL'}")
        return docs
    except Exception:
        logger.exception("Error fetching weather records")
        return []


def get_all_records(city: str, start_time=None, end_time=None) -> list[dict]:
    """Fetch weather records for a city, optionally filtered by time range."""
    try:
        start_time, end_time = normalize_and_validate_range(start_time, end_time)

        query = {"city": city}
        if start_time and end_time:
            # Ensure UTC-naive before querying Mongo
            start_time = start_time.replace(tzinfo=None)
            end_time = end_time.replace(tzinfo=None)
            query["timestamp"] = {"$gte": start_time, "$lte": end_time}

        docs = list(collection.find(query, {"_id": 0}).sort("timestamp", 1))
        logger.info(f"{city}: {len(docs)} record(s) fetched")
        return docs

    except Exception as e:
        logger.exception(f"Weather record query failed for {city}: {e}")
        return []
