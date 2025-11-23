# 🌦️ Weather gRPC Microservice

## 🚀 Overview

This project implements a modular **microservice architecture** for retrieving and managing weather data.
It uses a **gRPC backend**, a **FastAPI gateway**, and **MongoDB** for persistent storage.

---

## 🧱 System Architecture

| Layer             | Technology                           |
| ----------------- | ------------------------------------ |
| Gateway API       | FastAPI + Uvicorn                    |
| gRPC Backend      | Python gRPC + ProtoBuf               |
| Database          | MongoDB 6                            |
| Authentication    | Environment-based API Key Validation |
| Testing           | Pytest + pytest-cov                  |
| Code Quality / CI | Black + isort                        |
| Containerization  | Docker                               |

---

## 📂 Project Structure

```
weather-grpc/
│
├── gateway/         # FastAPI gateway (REST interface)
├── server/          # gRPC backend services and logic
├── client/          # CLI or API consumer for gRPC services
├── proto/           # Protocol buffer definitions
├── tests/           # Unit and integration tests
├── scripts/         # Development utilities
├── logs/            # Runtime and access logs
│
├── docker-compose.yaml   # Multi-service orchestration
├── Dockerfile            # Container build config
├── requirements.txt       # Dependencies
├── pyproject.toml         # Linting and formatting config
└── .env                   # Environment variables
```

---

## ⚙️ Setup & Usage

### 1. Environment Setup

Create a `.env` file at the project root:

```bash
OPENWEATHERMAP_KEY=          # API key for OpenWeatherMap integration
OPENWEATHERMAP_URL=          # Base URL for OpenWeatherMap API
GRPC_API_KEY=                # Authentication key for gRPC requests
GRPC_SERVER_ADDRESS=         # Host and port of the gRPC backend (e.g. localhost:50051)
MONGO_URI=                   # MongoDB connection URI
MONGO_DB=                    # Target MongoDB database name
FRONTEND_URL=                # (Optional) Frontend endpoint for CORS or UI integration
TIMEZONE=                    # Default timezone (e.g. Europe/Bucharest)
```

### 2. Run with Docker

```bash
.\scripts\run.ps1 -Rebuild
```

Running the project will start the following containers:

| Container Name           | Description                                             | 
| ------------------------ | ------------------------------------------------------- | 
| **weather_grpc_mongo**   | MongoDB instance used for data persistence              |
| **weather_grpc_server**  | gRPC backend service implementing core weather logic    | 
| **weather_grpc_gateway** | FastAPI gateway exposing REST endpoints                 | 
| **weather_grpc_client**  | Lightweight client used for testing                     | 

Other options:

| Flag       | Description                                                        |
| ---------- | ------------------------------------------------------------------ |
| `-Rebuild` | Rebuilds all containers and regenerates gRPC stubs                 |
| `-Start`   | Starts existing containers without rebuilding                      |
| `-NoCache` | Builds containers without using Docker cache                       |
| `-AppOnly` | Rebuilds only app services (FastAPI + gRPC), keeps MongoDB running |

---

## 🖥️ CLI to gRPC Server Flow

![cli_seq_diagram](media/cli_seq_diagram.png)

---

## 🔁 Frontend to gRPC Server via REST Gateway

![frontend_seq_diagram](media/frontend_seq_diagram.png)


## 🪵 Viewing Logs

All services log both to files in the `logs/` directory and to their respective container consoles.
You can stream live logs directly from Docker using:

```bash
docker logs -f weather_grpc_gateway
docker logs -f weather_grpc_server
```

Example output:


![gateway_logs](media/gateway_logs.png)



![server_logs](media/server_logs.png)



Logs can also be viewed in real time from **Docker Desktop** or any container monitoring tool.
Each service exposes its own tagged logger (e.g., `gateway`, `server.core.database`, `server.services.weather_service`) for easy filtering and debugging.

---

## 🧪 Testing & Coverage

Run **all tests**:

```bash
docker compose exec gateway pytest -v
docker compose exec weather_server pytest -v
```

![testing_logs](media/testing_logs.png)


Run with **coverage**:

```bash
docker compose exec gateway pytest --cov=gateway --cov-report=term-missing -v
docker compose exec weather_server pytest --cov=server --cov-report=term-missing -v
```

![testing_coverage_logs](media/testing_coverage_logs.png)


Or test it interactively from the CLI:

```bash
docker exec -it weather_grpc_client python client/app.py
```


![cli_testing](media/cli_testing.png)

---




