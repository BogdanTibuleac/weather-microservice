from datetime import datetime
from fastapi import APIRouter, Query

from constants import DEFAULT_RECORD_LIMIT
from gateway.grpc_client import (
    fetch_weather,
    fetch_history,
    fetch_filtered_history,
)
from server.models.weather import WeatherRecord

router = APIRouter(prefix="/weather", tags=["Weather"])


@router.get("/{city}", response_model=WeatherRecord)
def get_weather(city: str):
    """Return the current weather for a specific city."""
    return fetch_weather(city)


@router.get("/history/{city}")
def get_history(city: str, limit: int = DEFAULT_RECORD_LIMIT):
    """Return recent weather history for a city."""
    return fetch_history(city, limit)


@router.get("/filter/{city}", response_model=list[WeatherRecord])
def get_filtered_history(
    city: str,
    start_time: datetime = Query(..., description="Start time in ISO 8601 format"),
    end_time: datetime = Query(..., description="End time in ISO 8601 format"),
):
    """Return weather records for a city within a specific time range."""
    return fetch_filtered_history(city, start_time, end_time)
