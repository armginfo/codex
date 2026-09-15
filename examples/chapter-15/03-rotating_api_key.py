# rotating_api_key.py: dual-key client with on-failure refresh
import time
from dataclasses import dataclass
from typing import Callable

import httpx

@dataclass
class KeyMaterial:
    primary: str
    primary_version: int
    secondary: str | None
    fetched_at: float

class RotatingApiKeyClient:
    """Holds two keys at a time. Tries primary; on auth failure, refreshes
    from the vault and tries the secondary. Survives in-flight rotation."""

    def __init__(self, fetch_keys: Callable[[], KeyMaterial], refresh_after: int = 300):
        self._fetch = fetch_keys
        self._refresh_after = refresh_after
        self._material = self._fetch()

    def _maybe_refresh(self) -> None:
        if time.time() - self._material.fetched_at > self._refresh_after:
            self._material = self._fetch()

    def call(self, request_fn: Callable[[str], httpx.Response]) -> httpx.Response:
        self._maybe_refresh()
        # Try primary first.
        response = request_fn(self._material.primary)
        if response.status_code != 401:
            return response
        # Auth failed: maybe rotation has happened. Force-refresh and retry once.
        self._material = self._fetch()
        response = request_fn(self._material.primary)
        if response.status_code != 401:
            return response
        # Still 401: try the secondary (the previous key during grace window).
        if self._material.secondary:
            response = request_fn(self._material.secondary)
        return response
