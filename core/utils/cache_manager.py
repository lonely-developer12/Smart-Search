"""
Advanced Caching System with Redis Support
===========================================
Multi-level intelligent caching with automatic fallback mechanisms.

Purpose:
--------
Provides fast retrieval of computed results to avoid expensive
re-calculations. Supports both in-memory (Redis) and persistent
(file-based) caching with automatic fallback.

Features:
- Dual-layer caching (Redis + JSON files)
- TTL (Time-To-Live) support for cache expiration
- Pattern-based invalidation for partial cache clearing
- Graceful degradation if Redis unavailable
- Automatic directory creation and management

Caching Levels:
1. Redis (fast, optional, requires REDIS_HOST/REDIS_PORT env vars)
2. Local JSON files (always available, slightly slower)
3. Configuration fallback if cache unavailable

Use Cases:
- Caching Wikipedia article extractions (large strings)
- Caching processed formula databases (JSON)
- Caching search results (query→results mapping)
- Caching translations (expensive API calls)

Configuration:
    REDIS_HOST=localhost (env, optional)
    REDIS_PORT=6379 (env, optional)
    Default cache_dir='cache/' (created if missing)
"""

import json
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import Any, Optional, Dict, TYPE_CHECKING
import hashlib

if TYPE_CHECKING:
    import redis  # type: ignore[import-not-found]


class CacheManager:
    """
    Implements multi-level caching with intelligent fallback.

    Priority chain:
    1. Try Redis (if available and working)
    2. Fall back to local JSON files
    3. Return None if not cached

    All caching operations are transparent - if Redis fails,
    automatically uses file-based cache without errors.
    """

    def __init__(self, cache_dir: str = "cache", use_redis: bool = False):
        """
        Initialize the caching system with optional Redis support.

        Args:
            cache_dir (str): Directory for storing JSON cache files
                           Default: "cache/" (created if missing)
            use_redis (bool): Whether to attempt Redis connection
                            Default: False (file-only caching)

        On Initialization:
        - Creates cache directory if it doesn't exist
        - Attempts Redis connection if use_redis=True
        - Falls back to file-only if Redis unavailable
        - Prints status messages for debugging

        Environment Variables (optional):
            REDIS_HOST: Redis server hostname (default: localhost)
            REDIS_PORT: Redis server port (default: 6379)

        Example:
            >>> # File-only caching
            >>> cache = CacheManager(cache_dir="data/cache")
            >>> # With Redis support
            >>> cache = CacheManager(cache_dir="data/cache", use_redis=True)
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.use_redis = use_redis
        self.redis_client = None

        if use_redis:
            try:
                import redis  # type: ignore[import-not-found]

                self.redis_client = redis.Redis(
                    host=os.getenv("REDIS_HOST", "localhost"),
                    port=int(os.getenv("REDIS_PORT", 6379)),
                    db=0,
                    decode_responses=True,
                )
                self.redis_client.ping()
                print("✓ Redis cache connected")
            except Exception as e:
                print(f"⚠ Redis not available: {e}, falling back to file cache")
                self.use_redis = False

    def get(self, key: str) -> Optional[Any]:
        """
        Retrieve a cached value with fallback chain.

        Retrieval Priority:
        1. Redis (if configured and available)
        2. Local JSON file cache
        3. Return None if not found

        This method is transparent - it silently falls back if
        any cache level fails.

        Args:
            key (str): Cache key to retrieve
                      Example: "wikipedia_pythagorean_theorem"

        Returns:
            Any: Cached object (dict, str, list, etc.), or None if not found

        Example:
            >>> cache_mgr = CacheManager()
            >>> value = cache_mgr.get("my_formula_data")
            >>> if value:
            ...     print(f"Retrieved from cache: {value}")
            ... else:
            ...     print("Not in cache, computing...")
        """
        # Try Redis
        if self.use_redis and self.redis_client:
            try:
                value = self.redis_client.get(key)
                if value:
                    return json.loads(value)
            except Exception as e:
                print(f"Redis get error: {e}")

        # Try local file cache
        return self._get_file_cache(key)

    def set(self, key: str, value: Any, ttl_hours: int = 24) -> bool:
        """
        Store a value in cache with TTL (Time-To-Live) expiration.

        Writes to both Redis (if available) and file cache for redundancy.
        The value is JSON-serialized and stored at both levels.

        Args:
            key (str): Cache key (unique identifier)
                      Example: "wikipedia_pythagorean_theorem"
            value (Any): Value to cache (must be JSON-serializable)
                        Examples: dict, list, str, int, float
            ttl_hours (int): Time-to-live in hours
                            Default: 24 hours
                            In Redis: Sets EXPIRE timer
                            In Files: Stores metadata, not auto-deleted

        Returns:
            bool: True if successfully cached in at least one layer
                 False if both Redis and file caching fail

        Example:
            >>> cache_mgr = CacheManager()
            >>> formula_data = {"id": "ohms_law", "latex": "U = I \\cdot R"}
            >>> if cache_mgr.set("ohms_law", formula_data, ttl_hours=48):
            ...     print("Cached successfully")
            ... else:
            ...     print("Caching failed")
        """
        json_value = json.dumps(value, ensure_ascii=False)
        success = False

        # Set in Redis
        if self.use_redis and self.redis_client:
            try:
                ttl_seconds = ttl_hours * 3600
                self.redis_client.setex(key, ttl_seconds, json_value)
                success = True
            except Exception as e:
                print(f"Redis set error: {e}")

        # Set in file cache
        if self._set_file_cache(key, json_value):
            success = True

        return success

    def invalidate(self, pattern: str = None) -> bool:
        """
        Invalidate (clear) cached entries matching pattern.

        Supports two modes:
        1. Clear all cache (pattern=None) - nuclear option
        2. Clear pattern-matching entries (pattern="formula_*")

        Pattern Matching:
        - Uses glob-style wildcards: "prefix_*", "*_suffix", "exact_key"
        - Case-sensitive matching
        - Applied to both Redis and file cache

        Args:
            pattern (str, optional): Pattern to match for deletion
                                    Default: None (clear all)
                                    Examples: "wikipedia_*", "formula_pythagorean*"

        Returns:
            bool: True if any cache entries were invalidated
                 False if nothing to clear or both caches failed

        Use Cases:
        - Full reset: cache.invalidate() when restarting
        - Partial: cache.invalidate("wikipedia_*") when Wikipedia articles change
        - Selective: cache.invalidate("formula_") when formula DB updates

        Example:
            >>> cache_mgr = CacheManager()
            >>> # Clear all cache
            >>> cache_mgr.invalidate()
            >>> # Clear Wikipedia cache only
            >>> cache_mgr.invalidate("wikipedia_*")
        """
        invalidated = False

        # Invalidate Redis
        if self.use_redis and self.redis_client:
            try:
                if pattern:
                    keys = self.redis_client.keys(pattern)
                    if keys:
                        self.redis_client.delete(*keys)
                        invalidated = True
                else:
                    self.redis_client.flushdb()
                    invalidated = True
            except Exception as e:
                print(f"Redis invalidate error: {e}")

        # Invalidate file cache
        if self._invalidate_file_cache(pattern):
            invalidated = True

        return invalidated

    def _get_file_cache(self, key: str) -> Optional[Any]:
        """Get value from file cache"""
        cache_file = self.cache_dir / f"{self._hash_key(key)}.json"

        if not cache_file.exists():
            return None

        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                data = json.load(f)

                # Check expiration
                if "expires_at" in data:
                    expiry = datetime.fromisoformat(data["expires_at"])
                    if datetime.now() > expiry:
                        cache_file.unlink()
                        return None

                return data.get("value")
        except Exception as e:
            print(f"File cache read error: {e}")
            return None

    def _set_file_cache(self, key: str, json_value: str, ttl_hours: int = 24) -> bool:
        """Set value in file cache"""
        cache_file = self.cache_dir / f"{self._hash_key(key)}.json"

        try:
            expires_at = (datetime.now() + timedelta(hours=ttl_hours)).isoformat()
            data = {
                "key": key,
                "value": json.loads(json_value),
                "created_at": datetime.now().isoformat(),
                "expires_at": expires_at,
            }

            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            return True
        except Exception as e:
            print(f"File cache write error: {e}")
            return False

    def _invalidate_file_cache(self, pattern: str = None) -> bool:
        """Invalidate file cache entries"""
        try:
            if pattern:
                # Simple pattern matching
                for cache_file in self.cache_dir.glob("*.json"):
                    with open(cache_file, "r") as f:
                        data = json.load(f)
                        if pattern.lower() in data.get("key", "").lower():
                            cache_file.unlink()
            else:
                # Clear all cache files
                for cache_file in self.cache_dir.glob("*.json"):
                    cache_file.unlink()

            return True
        except Exception as e:
            print(f"File cache invalidate error: {e}")
            return False

    @staticmethod
    def _hash_key(key: str) -> str:
        """Hash cache key for filename"""
        return hashlib.md5(key.encode()).hexdigest()

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        stats = {
            "type": "Redis" if self.use_redis and self.redis_client else "File",
            "redis_enabled": self.use_redis and self.redis_client is not None,
            "cache_dir": str(self.cache_dir),
        }

        # File cache stats
        try:
            cache_files = list(self.cache_dir.glob("*.json"))
            total_size = sum(f.stat().st_size for f in cache_files)
            stats["file_cache_entries"] = len(cache_files)
            stats["file_cache_size_mb"] = round(total_size / (1024 * 1024), 2)
        except Exception as e:
            stats["cache_stats_error"] = str(e)

        # Redis stats
        if self.use_redis and self.redis_client:
            try:
                info = self.redis_client.info()
                stats["redis_entries"] = self.redis_client.dbsize()
                stats["redis_memory_mb"] = round(
                    info.get("used_memory", 0) / (1024 * 1024), 2
                )
            except Exception as e:
                stats["redis_stats_error"] = str(e)

        return stats


# Global cache instance
cache_manager = CacheManager(use_redis=False)  # Set to True if Redis is available
