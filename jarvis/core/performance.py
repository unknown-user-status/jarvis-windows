"""JARVIS Performance Optimization Configuration."""
import time
import logging
from functools import lru_cache
from typing import Optional, Dict, Any
import asyncio

logger = logging.getLogger("jarvis.performance")


class PerformanceCache:
    """Simple in-memory cache for frequently accessed system information."""

    def __init__(self):
        self._cache: Dict[str, tuple[Any, float]] = {}
        self._default_ttl = 30  # 30 seconds default TTL

    def get(self, key: str, ttl: Optional[float] = None) -> Optional[Any]:
        """Get cached value if not expired."""
        if ttl is None:
            ttl = self._default_ttl

        if key in self._cache:
            value, timestamp = self._cache[key]
            if time.time() - timestamp < ttl:
                return value
            else:
                # Expired, remove from cache
                del self._cache[key]
        return None

    def set(self, key: str, value: Any):
        """Set cached value with current timestamp."""
        self._cache[key] = (value, time.time())

    def clear(self):
        """Clear all cached values."""
        self._cache.clear()

    def invalidate(self, key: str):
        """Invalidate specific cache key."""
        if key in self._cache:
            del self._cache[key]


# Global cache instance
perf_cache = PerformanceCache()


async def cached_system_info(ttl: float = 60):
    """Cached system info with TTL."""
    cached = perf_cache.get("system_info", ttl)
    if cached is not None:
        return cached

    # Import here to avoid circular dependency
    from jarvis.tools import win_control
    result = await win_control.get_system_info()
    perf_cache.set("system_info", result)
    return result


async def cached_battery_status(ttl: float = 30):
    """Cached battery status with TTL."""
    cached = perf_cache.get("battery_status", ttl)
    if cached is not None:
        return cached

    from jarvis.tools import win_control
    result = await win_control.get_battery_status()
    perf_cache.set("battery_status", result)
    return result


async def cached_cpu_usage(ttl: float = 10):
    """Cached CPU usage with TTL (short TTL for dynamic data)."""
    cached = perf_cache.get("cpu_usage", ttl)
    if cached is not None:
        return cached

    from jarvis.tools import win_control
    result = await win_control.get_cpu_usage()
    perf_cache.set("cpu_usage", result)
    return result


async def cached_memory_usage(ttl: float = 30):
    """Cached memory usage with TTL."""
    cached = perf_cache.get("memory_usage", ttl)
    if cached is not None:
        return cached

    from jarvis.tools import win_control
    result = await win_control.get_memory_usage()
    perf_cache.set("memory_usage", result)
    return result


def clear_all_caches():
    """Clear all performance caches."""
    perf_cache.clear()
    logger.info("All performance caches cleared")


def get_cache_stats() -> str:
    """Get cache statistics."""
    return f"Cache entries: {len(perf_cache._cache)}"


# Performance monitoring
class PerformanceMonitor:
    """Monitor and log performance metrics."""

    def __init__(self):
        self._metrics: Dict[str, list[float]] = {}

    def record(self, operation: str, duration: float):
        """Record operation duration."""
        if operation not in self._metrics:
            self._metrics[operation] = []
        self._metrics[operation].append(duration)

        # Keep only last 100 measurements
        if len(self._metrics[operation]) > 100:
            self._metrics[operation] = self._metrics[operation][-100:]

    def get_stats(self, operation: str) -> Dict[str, float]:
        """Get performance statistics for an operation."""
        if operation not in self._metrics or not self._metrics[operation]:
            return {}

        durations = self._metrics[operation]
        return {
            "count": len(durations),
            "avg": sum(durations) / len(durations),
            "min": min(durations),
            "max": max(durations),
        }

    def get_all_stats(self) -> Dict[str, Dict[str, float]]:
        """Get all performance statistics."""
        return {op: self.get_stats(op) for op in self._metrics}


# Global performance monitor
perf_monitor = PerformanceMonitor()
