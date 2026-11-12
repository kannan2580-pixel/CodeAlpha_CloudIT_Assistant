"""
In-Memory TTL Cache Manager for Online Documentation Retrieval.

Features:
- Thread-safe, lightweight in-memory cache (< 1 MB footprint).
- Configurable TTL (Time-To-Live, default 3600s / 1 hour).
- LRU-style max size enforcement (default 200 entries) preventing memory leaks.
- Zero external background processes or daemons.
"""

import threading
import time
from typing import Any, Dict, Optional


class OnlineDocCache:
    """Thread-safe in-memory cache with TTL expiration and bounded capacity."""

    def __init__(self, max_size: int = 200, default_ttl_seconds: int = 3600) -> None:
        self.max_size = max_size
        self.default_ttl = default_ttl_seconds
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()

    def get(self, key: str) -> Optional[Any]:
        """Retrieve cached value if present and unexpired."""
        with self._lock:
            if key not in self._cache:
                return None

            entry = self._cache[key]
            current_time = time.time()
            if current_time > entry["expires_at"]:
                # Expired entry
                del self._cache[key]
                return None

            # Update access timestamp for LRU-style freshness
            entry["last_accessed"] = current_time
            return entry["data"]

    def set(self, key: str, data: Any, ttl_seconds: Optional[int] = None) -> None:
        """Store value with expiration timestamp. Prunes oldest entries if capacity is reached."""
        ttl = ttl_seconds if ttl_seconds is not None else self.default_ttl
        now = time.time()

        with self._lock:
            # Capacity check
            if len(self._cache) >= self.max_size and key not in self._cache:
                self._prune_lru()

            self._cache[key] = {
                "data": data,
                "created_at": now,
                "last_accessed": now,
                "expires_at": now + ttl,
            }

    def _prune_lru(self) -> None:
        """Remove the least recently accessed item when cache is full."""
        if not self._cache:
            return

        # First prune any expired items
        now = time.time()
        expired_keys = [k for k, v in self._cache.items() if now > v["expires_at"]]
        for k in expired_keys:
            del self._cache[k]

        # If still over capacity, evict the oldest accessed entry
        if len(self._cache) >= self.max_size:
            oldest_key = min(self._cache.keys(), key=lambda k: self._cache[k]["last_accessed"])
            del self._cache[oldest_key]

    def clear(self) -> None:
        """Clear all cached entries."""
        with self._lock:
            self._cache.clear()

    def size(self) -> int:
        """Return the current number of cached entries."""
        with self._lock:
            return len(self._cache)

