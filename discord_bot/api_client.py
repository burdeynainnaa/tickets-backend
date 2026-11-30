import logging
from typing import Any

import requests

logger = logging.getLogger(__name__)

MAX_QUERY_LENGTH = 100


class EventifyApiError(Exception):
    """Raised when the Eventify backend API returns an error or is unreachable."""


class EventifyApiClient:
    def __init__(self, base_url: str, timeout: float = 5.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def search_events(self, query: str = "") -> list[dict[str, Any]]:
        cleaned = query.strip()[:MAX_QUERY_LENGTH]
        params: dict[str, str] = {}
        if cleaned:
            params["title"] = cleaned

        data = self._get("/events/", params=params)
        if isinstance(data, list):
            return data
        if isinstance(data, dict) and isinstance(data.get("results"), list):
            return data["results"]
        return []

    def get_event_detail(self, event_id: int) -> dict[str, Any] | None:
        if event_id <= 0:
            return None
        try:
            data = self._get(f"/events/{event_id}/")
        except EventifyApiError as exc:
            if "404" in str(exc):
                return None
            raise
        return data if isinstance(data, dict) else None

    def _get(self, path: str, params: dict[str, str] | None = None) -> Any:
        url = f"{self.base_url}{path}"
        try:
            response = requests.get(url, params=params, timeout=self.timeout)
        except requests.RequestException as exc:
            logger.warning("Failed to reach Eventify API at %s: %s", url, exc)
            raise EventifyApiError("Сервіс подій тимчасово недоступний.") from exc

        if response.status_code == 404:
            raise EventifyApiError("HTTP 404")

        if response.status_code >= 400:
            logger.error(
                "Eventify API returned status %s for %s", response.status_code, url
            )
            raise EventifyApiError("Не вдалося отримати дані про події.")

        try:
            return response.json()
        except ValueError as exc:
            logger.error("Invalid JSON from Eventify API at %s", url)
            raise EventifyApiError("Некоректна відповідь від сервера.") from exc
