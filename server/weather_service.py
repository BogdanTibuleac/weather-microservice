import grpc
import weather_pb2
import weather_pb2_grpc
import api_client, database, auth

class WeatherServiceImpl(weather_pb2_grpc.WeatherServiceServicer):
    def GetWeather(self, request, context):
        if not auth.validate_api_key(request.api_key):
            context.abort(grpc.StatusCode.PERMISSION_DENIED, "Invalid API key")

        weather = api_client.get_weather_data(request.city)
        database.save_weather(weather.dict())  # convert Pydantic to dict

        return weather_pb2.WeatherResponse(**weather.dict())
