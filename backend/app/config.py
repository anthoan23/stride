"""Application configuration."""

import os


class Config:
    """Base configuration loaded from environment variables."""

    APP_ENV: str = os.getenv("APP_ENV", "development")
    SERVICE_NAME: str = "stride-api"
    VERSION: str = "0.1.0"
