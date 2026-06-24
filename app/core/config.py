"""Application configuration loaded from environment variables."""

# pyrefly: ignore [missing-import]
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All runtime config comes from the .env file or the shell environment."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Groq / LLM provider
    groq_api_key: str
    groq_base_url: str = "https://api.groq.com/openai/v1"
    llm_model: str = "llama-3.1-8b-instant"

    # Application
    app_name: str = "AI Intern Task API"
    app_version: str = "1.0.0"
    log_level: str = "INFO"


settings = Settings()  # type: ignore[call-arg]
