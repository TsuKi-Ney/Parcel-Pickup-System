from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Campus Safe Runner API"
    api_v1_prefix: str = "/api/v1"
    sqlite_path: str = "data/campus_safe_runner.db"
    secret_key: str = Field(default="change-this-for-production", min_length=16)
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def sqlite_url(self) -> str:
        absolute_path = Path(self.sqlite_path).resolve()
        absolute_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{absolute_path.as_posix()}"

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


settings = Settings()

