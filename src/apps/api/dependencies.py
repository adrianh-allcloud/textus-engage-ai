"""FastAPI dependency factories. Tests override via app.dependency_overrides[get_X_service]."""

from functools import lru_cache

import urllib3

from .services.hubspot import HubspotService
from .services.webhook_publisher import WebhookPublisher
from .settings import get_secrets, settings

# Single PoolManager shared across services within a warm Lambda container.
_http = urllib3.PoolManager()


@lru_cache(maxsize=1)
def get_webhook_publisher() -> WebhookPublisher:
    return WebhookPublisher(event_bus_name=settings.event_bus_name)


def get_hubspot_service() -> HubspotService:
    """No lru_cache: get_secrets' own cache handles rotation; rebuilding per-request is cheap."""
    secrets = get_secrets()
    return HubspotService(
        http=_http,
        api_key=secrets.hubspot_api_key,
        base_url=settings.hubspot_base_url,
    )
