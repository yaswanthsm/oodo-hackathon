import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


class Settings:
    APP_NAME: str = "Dayflow HRMS"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./dayflow.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dayflow-hrms-secret-key-change-in-prod")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "10080"))
    CORS_ORIGINS: list = ["*"]


settings = Settings()
