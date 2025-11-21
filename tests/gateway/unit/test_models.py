from server.models.weather import WeatherModel

def test_weather_model_creation():
    weather = WeatherModel(
        city="London",
        temperature=15.4,
        description="clear sky",
        humidity=70.0,
        wind_speed=4.5
    )

    assert weather.city == "London"
    assert weather.temperature == 15.4
    assert weather.description == "clear sky"
    assert weather.humidity == 70.0
    assert weather.wind_speed == 4.5
