import os
import requests
from models import WeatherModel
import os
OPENWEATHERMAP_URL = os.getenv("OPENWEATHERMAP_URL")


def get_weather_data(city: str) -> WeatherModel:
    """
    Fetch current weather data for a given city from the OpenWeatherMap API.
    Returns a WeatherModel instance.
    """
    api_key = os.getenv("OPENWEATHERMAP_KEY")
    if not api_key:
        raise ValueError("OPENWEATHERMAP_KEY not set in environment variables")

    params = {"q": city, "appid": api_key, "units": "metric"}
    response = requests.get(OPENWEATHERMAP_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    return WeatherModel(
        city=data["name"],
        temperature=data["main"]["temp"],
        description=data["weather"][0]["description"],
        humidity=data["main"]["humidity"],
        wind_speed=data["wind"]["speed"],
    )
