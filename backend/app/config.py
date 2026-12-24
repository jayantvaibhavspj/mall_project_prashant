import os


class Settings:
    """Application configuration loaded from environment variables."""

    APP_NAME: str = "SmartMall API"
    APP_VERSION: str = "1.0.0-sem1"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./smartmall.db")
    CORS_ORIGINS: list[str] = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
    ).split(",")


settings = Settings()
