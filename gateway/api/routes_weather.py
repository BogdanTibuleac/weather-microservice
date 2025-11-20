from fastapi import APIRouter

from constants import DEFAULT_RECORD_LIMIT
from gateway.grpc_client import fetch_history, fetch_weather
from server.models.weather import WeatherRecord

router = APIRouter(prefix="/weather", tags=["Weather"])

@router.get("/{city}", response_model=WeatherRecord)
def get_weather(city: str):
    return fetch_weather(city)

@router.get("/history/{city}")
def get_history(city: str, limit: int = DEFAULT_RECORD_LIMIT):
    return fetch_history(city, limit)
