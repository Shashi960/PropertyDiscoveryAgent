from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    groq_base_url: str = "https://api.groq.com/openai/v1"
    fastapi_host: str = "0.0.0.0"
    fastapi_port: int = 8000
    streamlit_api_url: str = "http://localhost:8000"
    log_level: str = "INFO"

    @property
    def data_dir(self) -> Path:
        return Path(__file__).resolve().parents[2] / "data"


settings = Settings()
