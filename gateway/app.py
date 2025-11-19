import logging
import os
from dotenv import load_dotenv

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from gateway.api.routes_weather import router as weather_router
from gateway.core.exceptions import register_exception_handlers
from gateway.core.log_config import setup_logging

# Load environment variables
load_dotenv()

setup_logging()
logger = logging.getLogger("gateway")

app = FastAPI(title="Weather Gateway API", version="1.0.0")

# Read frontend URL from .env (fallback to localhost:3000)
frontend_url = os.getenv("FRONTEND_URL")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(weather_router)
register_exception_handlers(app)

logger.info("Gateway started successfully and logging initialized.")
logger.info(f"CORS allowed origin: {frontend_url}")
