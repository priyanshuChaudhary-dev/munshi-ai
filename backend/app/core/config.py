
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

# Locate the root project directory
ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    DATABASE_URL: str
    APP_ENV: Literal["development", "production"] = "development"
    GOOGLE_CLIENT_ID: str | None = None
    GOOGLE_CLIENT_SECRET: str | None = None
    GOOGLE_REDIRECT_URI: str = "http://localhost:8000/api/auth/callback"
    FRONTEND_URL: str = "http://localhost:5173"
    SESSION_SECRET: str | None = Field(default=None, min_length=32)
    SESSION_MAX_AGE_SECONDS: int = Field(default=28800, ge=300, le=604800)
    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "qwen3.5:4b"
    OLLAMA_TIMEOUT_SECONDS: int = Field(default=90, ge=5, le=300)

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @model_validator(mode="after")
    def validate_production_auth(self):
        if self.APP_ENV == "production":
            required_settings = {
                "GOOGLE_CLIENT_ID": self.GOOGLE_CLIENT_ID,
                "GOOGLE_CLIENT_SECRET": self.GOOGLE_CLIENT_SECRET,
                "GOOGLE_REDIRECT_URI": self.GOOGLE_REDIRECT_URI,
                "FRONTEND_URL": self.FRONTEND_URL,
                "SESSION_SECRET": self.SESSION_SECRET,
            }
            missing = [
                name for name, value in required_settings.items()
                if not value
            ]
            if missing:
                raise ValueError(
                    "Production requires configured authentication settings: "
                    + ", ".join(missing)
                )
            if not self.GOOGLE_REDIRECT_URI.startswith("https://"):
                raise ValueError(
                    "GOOGLE_REDIRECT_URI must use HTTPS in production"
                )
            if not self.FRONTEND_URL.startswith("https://"):
                raise ValueError("FRONTEND_URL must use HTTPS in production")

        return self

    @property
    def google_oauth_configured(self) -> bool:
        return bool(
            self.GOOGLE_CLIENT_ID
            and self.GOOGLE_CLIENT_SECRET
            and self.SESSION_SECRET
        )

    @property
    def frontend_origin(self) -> str:
        return self.FRONTEND_URL.rstrip("/")

    @property
    def ollama_chat_url(self) -> str:
        return f"{self.OLLAMA_BASE_URL.rstrip('/')}/api/chat"

    @property
    def sqlalchemy_database_url(self):
        url = make_url(self.DATABASE_URL)
        return url.set(drivername="postgresql+psycopg")


settings = Settings()
