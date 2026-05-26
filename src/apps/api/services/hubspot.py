"""HubSpot CRM contact update service."""

import json

import urllib3

from .exceptions import (
    ServiceMisconfigured,
    UpstreamConnectionError,
    UpstreamNotFound,
    UpstreamRejected,
    UpstreamServerError,
    UpstreamTimeout,
)


class HubspotService:
    def __init__(
        self,
        *,
        http: urllib3.PoolManager,
        api_key: str,
        base_url: str,
    ):
        if not api_key:
            raise ServiceMisconfigured("hubspot_api_key not configured")
        self._http = http
        self._api_key = api_key
        self._base_url = base_url

    def update_contact(self, hubspot_vid: str, properties: dict) -> None:
        url = f"{self._base_url}/crm/v3/objects/contacts/{hubspot_vid}"
        try:
            resp = self._http.request(
                "PATCH",
                url,
                body=json.dumps({"properties": properties}).encode(),
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
                timeout=urllib3.Timeout(connect=5, read=20),
            )
        except urllib3.exceptions.MaxRetryError:
            raise UpstreamConnectionError("hubspot")
        except urllib3.exceptions.TimeoutError:
            raise UpstreamTimeout("hubspot")

        if resp.status == 200:
            return
        if resp.status == 404:
            raise UpstreamNotFound(hubspot_vid)
        if 400 <= resp.status < 500:
            # 4xx non-404 (e.g., 400 invalid property, 422 validation error)
            raise UpstreamRejected(f"hubspot HTTP {resp.status}")
        raise UpstreamServerError(f"hubspot HTTP {resp.status}")
