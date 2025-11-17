import os
import sys
sys.path.append("/app/server")

import grpc
import weather_pb2
import weather_pb2_grpc
from models import WeatherModel


def main():
    grpc_server_address = "weather_server:50051"

    with grpc.insecure_channel(grpc_server_address) as channel:
        stub = weather_pb2_grpc.WeatherServiceStub(channel)
        city = input("Enter city name: ").strip()
        if not city:
            print("No city entered. Exiting.")
            return

        api_key = os.getenv("GRPC_API_KEY", "supersecretkey")
        req = weather_pb2.WeatherRequest(city=city, api_key=api_key)
        res = stub.GetWeather(req)

        weather = WeatherModel(
            city=res.city,
            temperature=res.temperature,
            description=res.description,
            humidity=res.humidity,
            wind_speed=res.wind_speed
        )

        print("\nWeather (validated model):")
        print(weather.json(indent=4))


if __name__ == "__main__":
    main()
