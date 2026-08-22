import os
from pathlib import Path
from dotenv import load_dotenv

backend_dir = Path(__file__).resolve().parents[1]
repo_dir = Path(__file__).resolve().parents[2]

load_dotenv(repo_dir / ".env")
load_dotenv(backend_dir / ".env", override=True)


class Settings:
    APP_NAME: str = "Nexora AI HRMS"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./nexora.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "nexora-ai-hrms-secret-key-change-in-prod")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "10080"))
    CORS_ORIGINS: list = ["*"]


settings = Settings()
