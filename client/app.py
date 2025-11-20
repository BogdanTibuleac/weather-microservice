import os
import sys
import grpc
from server.models.weather import WeatherModel
from proto import weather_pb2, weather_pb2_grpc


def main():
    grpc_server_address = os.getenv("GRPC_SERVER_ADDRESS", "weather_server:50051")

    with grpc.insecure_channel(grpc_server_address) as channel:
        stub = weather_pb2_grpc.WeatherServiceStub(channel)
        city = input("Enter city name: ").strip()
        if not city:
            print("No city entered. Exiting.")
            return

        api_key = os.getenv("GRPC_API_KEY", "supersecretkey")
        req = weather_pb2.WeatherRequest(city=city, api_key=api_key)

        try:
            res = stub.GetWeather(req)
            weather = WeatherModel(
                city=res.city,
                temperature=res.temperature,
                description=res.description,
                humidity=res.humidity,
                wind_speed=res.wind_speed
            )

            print("\nWeather (validated model):")
            print(weather.model_dump_json(indent=4))

        except grpc.RpcError as e:
            code = e.code()
            msg = e.details() or "Unexpected error"
            print(f"\n[Error] {code.name}: {msg}")
            sys.exit(1)


if __name__ == "__main__":
    main()
