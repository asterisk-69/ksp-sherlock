import os
from typing import Any, List, Union
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "KSP Insight Copilot"
    
    # Environment config
    ENVIRONMENT: str = "development" # "development", "production", "testing"
    DEBUG: bool = True

    # CORS configuration
    # Example: ["http://localhost:5173", "http://localhost:3000"]
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # SQLite Database connection URI
    DATABASE_URL: str = "sqlite:///./ksp_insight_copilot.db"

    @property
    def database_url_resolved(self) -> str:
        url = self.DATABASE_URL
        if url.startswith("sqlite:///./"):
            # Resolve relative to the backend base folder
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            db_file = url.replace("sqlite:///./", "")
            return f"sqlite:///{os.path.join(base_dir, db_file)}"
        return url

    # Logging levels
    LOG_LEVEL: str = "INFO"

    # Gemini configuration
    GEMINI_API_KEY: str = ""

    model_config = SettingsConfigDict(
        case_sensitive=True,
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

