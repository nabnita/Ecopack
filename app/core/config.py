"""
EcoPack — Core Configuration
Loads environment variables via Pydantic Settings.
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    # Application
    app_name: str = "EcoPack — Sustainable Packaging AI"
    app_env: str = Field(default="development", alias="APP_ENV")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    debug: bool = Field(default=True, alias="DEBUG")

    # Google Gemini AI
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-1.5-flash", alias="GEMINI_MODEL")
    gemini_max_tokens: int = Field(default=1024, alias="GEMINI_MAX_TOKENS")

    # Paths
    model_path: str = Field(default="models/model.joblib", alias="MODEL_PATH")

    @property
    def model_full_path(self) -> Path:
        return BASE_DIR / self.model_path

    @property
    def templates_dir(self) -> Path:
        return BASE_DIR / "app" / "templates"

    @property
    def static_dir(self) -> Path:
        return BASE_DIR / "app" / "static"

    model_config = {
        "env_file": str(BASE_DIR / ".env"),
        "populate_by_name": True,
        "protected_namespaces": ("settings_",),
    }


@lru_cache()
def get_settings() -> Settings:
    return Settings()
