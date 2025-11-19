import os

import requests

from server.models.weather import WeatherModel

OPENWEATHERMAP_URL = os.getenv("OPENWEATHERMAP_URL")


def get_weather_data(city: str) -> WeatherModel:
    """Fetch weather data from OpenWeatherMap and return a validated model."""
    api_key = os.getenv("OPENWEATHERMAP_KEY")
    if not api_key:
        raise ValueError("OPENWEATHERMAP_KEY not set in environment variables")

    if not OPENWEATHERMAP_URL:
        raise ValueError("OPENWEATHERMAP_URL not set in environment variables")

    params = {"q": city, "appid": api_key, "units": "metric"}

    try:
        response = requests.get(OPENWEATHERMAP_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        if response.status_code == 404:
            raise ValueError(f"City '{city}' not found.")
        raise RuntimeError(f"HTTP error while fetching weather data: {e}")
    except requests.exceptions.RequestException as e:
        # Timeout, connection, or network issues
        raise RuntimeError(f"Network error fetching weather data: {e}")

    data = response.json()

    return WeatherModel(
        city=data.get("name", city),
        temperature=data["main"]["temp"],
        description=data["weather"][0]["description"],
        humidity=data["main"]["humidity"],
        wind_speed=data["wind"]["speed"],
    )
