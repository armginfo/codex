# vault_secrets.py: just-in-time secret fetch with TTL cache
import os
import time
import threading
from dataclasses import dataclass

import hvac   # HashiCorp Vault client

@dataclass(frozen=True)
class CachedSecret:
    value: str
    fetched_at: float
    ttl_seconds: int

class VaultSecretClient:
    """Fetch secrets just-in-time. Never persists to disk. Never logs the value."""

    def __init__(self, vault_addr: str, role_name: str, default_ttl_seconds: int = 120):
        self._addr = vault_addr
        self._role = role_name
        self._ttl = default_ttl_seconds
        self._cache: dict[str, CachedSecret] = {}
        self._lock = threading.Lock()
        self._client = hvac.Client(url=vault_addr)
        self._authenticate()

    def _authenticate(self) -> None:
        # Workload identity, not a static token. On Kubernetes the JWT is
        # injected by the platform and proves which workload is calling.
        with open("/var/run/secrets/kubernetes.io/serviceaccount/token") as f:
            jwt = f.read()
        self._client.auth.kubernetes.login(role=self._role, jwt=jwt)

    def get(self, path: str, key: str) -> str:
        cache_key = f"{path}#{key}"
        with self._lock:
            cached = self._cache.get(cache_key)
            if cached and (time.time() - cached.fetched_at) < cached.ttl_seconds:
                return cached.value

            # Cache miss or expired. Fetch from vault.
            response = self._client.secrets.kv.v2.read_secret_version(path=path)
            value = response["data"]["data"][key]
            ttl = int(response["data"]["metadata"].get("custom_metadata", {})
                      .get("ttl_seconds", self._ttl))
            self._cache[cache_key] = CachedSecret(
                value=value, fetched_at=time.time(), ttl_seconds=ttl
            )
            return value

    def invalidate(self, path: str, key: str) -> None:
        with self._lock:
            self._cache.pop(f"{path}#{key}", None)
