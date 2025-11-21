from datetime import datetime
import os
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

TIMEZONE = os.getenv("TIMEZONE", "UTC")  # Default to UTC if not set


class WeatherModel(BaseModel):
    city: str = Field(..., json_schema_extra={"example": "London"})
    temperature: float = Field(..., json_schema_extra={"example": 15.4})
    description: str = Field(..., json_schema_extra={"example": "clear sky"})
    humidity: float = Field(..., json_schema_extra={"example": 70.0})
    wind_speed: float = Field(..., json_schema_extra={"example": 4.5})


class WeatherRecord(WeatherModel):
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(ZoneInfo(TIMEZONE))
    )
