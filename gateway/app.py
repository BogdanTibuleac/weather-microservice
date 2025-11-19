import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from gateway.api.routes_weather import router as weather_router
from gateway.core.exceptions import register_exception_handlers
from gateway.core.log_config import setup_logging


setup_logging()
logger = logging.getLogger("gateway")

app = FastAPI(title="Weather Gateway API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(weather_router)
register_exception_handlers(app)

logger.info("✅ Gateway started successfully and logging initialized.")
