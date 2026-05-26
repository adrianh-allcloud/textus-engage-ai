"""Typed environment config + validated secrets fetcher for the API service."""

from functools import lru_cache

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from lib.secrets import get_secret_json


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        case_sensitive=False,
        extra="ignore",
    )

    secrets_name: str = Field(...)
    event_bus_name: str = Field(...)
    textus_base_url: str = Field("https://next.textus.com")
    hubspot_base_url: str = Field("https://api.hubapi.com")


settings = Settings()


class Secrets(BaseModel):
    """Validated contents of the api_keys secret. Every field is required; missing key → ValidationError on first fetch."""

    model_config = {"extra": "ignore"}  # tolerate extra keys (e.g., zoominfo creds used elsewhere)

    hubspot_api_key: str = Field(..., min_length=1)
    textus_api_key: str = Field(..., min_length=1)
    textus_account_slug: str = Field(..., min_length=1)
    textus_webhook_secret: str = Field(..., min_length=1)
    hubspot_webhook_secret: str = Field(..., min_length=1)
    agent_api_key: str = Field(..., min_length=1)


@lru_cache(maxsize=1)
def get_secrets() -> Secrets:
    """Note: STRONGER cache than lib.secrets' 5-min TTL — held for container lifetime. Tests must call get_secrets.cache_clear()."""
    return Secrets.model_validate(get_secret_json(settings.secrets_name))
