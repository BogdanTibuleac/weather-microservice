from fastapi import APIRouter
from server.models import WeatherRecord
from gateway.grpc_client import fetch_weather, fetch_history

router = APIRouter(prefix="/weather", tags=["Weather"])

@router.get("/{city}", response_model=WeatherRecord)
def get_weather(city: str):
    return fetch_weather(city)

@router.get("/history/{city}")
def get_history(city: str, limit: int = 10):
    return fetch_history(city, limit)
