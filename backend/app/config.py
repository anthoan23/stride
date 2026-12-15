"""Application configuration."""

import os


class Config:
    """Base configuration loaded from environment variables."""

    APP_ENV: str = os.getenv("APP_ENV")
    SERVICE_NAME: str = "stride-api"
    VERSION: str = "0.1.0"
    QDRANT_URL: str = os.getenv("QDRANT_URL")
    QDRANT_COLLECTION: str = os.getenv("QDRANT_COLLECTION")
