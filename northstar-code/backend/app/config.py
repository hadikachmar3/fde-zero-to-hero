"""Load and validate the API configuration in one place.
Other backend modules call get_settings() to obtain the connection settings."""

# Python standard library: lru_cache reuses the Settings result between calls.
from functools import lru_cache

# Python standard library: Path builds file and folder paths across operating systems.
from pathlib import Path

# Pydantic: Field constrains the port and SecretStr masks the password.
from pydantic import AwareDatetime, Field, SecretStr

# pydantic-settings: BaseSettings reads environment/.env values; SettingsConfigDict configures that
# loading.
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Group typed settings and validate them; these fields remain accessible attributes."""
    model_config = SettingsConfigDict(
        # Resolve the lecture configuration from the code folder, regardless of cwd.
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",

        env_ignore_empty=True,
    )

    postgres_host: str = "127.0.0.1"
    postgres_port: int = Field(default=55432, ge=1, le=65535)
    postgres_db: str = "northstar"
    postgres_user: str = "northstar"
    # SecretStr masks the value in representations; reveal it only for the driver.
    postgres_password: SecretStr

    demo_evaluated_at: AwareDatetime | None = None
    
    llm_provider: str = "ollama"
    llm_model: str = "gemma4:latest"
    # * Only needed when LLM_PROVIDER=anthropic (05.04E).
    anthropic_api_key: SecretStr | None = None
    google_api_key: SecretStr | None = None
    app_password: SecretStr | None = None
    frontend_url: str = "http://localhost:5173"
    
# Reuse loaded settings; restart Python after changing .env.
@lru_cache
def get_settings() -> Settings:
    # Reuse validated settings. Restart the backend after changing the environment.
    return Settings()
