from pymongo import MongoClient
from models import WeatherRecord
from datetime import datetime
import os

# Get connection parameters from environment or defaults
MONGO_URI = os.getenv("MONGO_URI", "mongodb://weather_grpc_mongo:27017/")
DB_NAME = os.getenv("MONGO_DB", "weather_db")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db["weather_data"]

def save_weather(data: dict):
    record = WeatherRecord(**data)
    collection.insert_one(record.dict())

def get_latest_records(limit: int = 10):
    docs = collection.find({}, {"_id": 0}).sort("timestamp", -1).limit(limit)
    return list(docs)