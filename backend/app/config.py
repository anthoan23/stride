"""Application configuration."""

import os


class Config:
    """Base configuration loaded from environment variables."""

    APP_ENV: str = os.getenv("APP_ENV", "development")
    SERVICE_NAME: str = "stride-api"
    VERSION: str = "0.1.0"
    QDRANT_URL: str = os.getenv("QDRANT_URL", "http://localhost:6333")
    QDRANT_COLLECTION: str = os.getenv("QDRANT_COLLECTION", "products")
