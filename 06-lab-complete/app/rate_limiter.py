"""Rate limiting with Redis backend and in-memory fallback."""

import time
from collections import defaultdict, deque

from fastapi import HTTPException
import redis

from app.config import settings


_redis_client = None
_windows: dict[str, deque] = defaultdict(deque)


def _get_redis_client():
    global _redis_client
    if _redis_client is not None:
        return _redis_client
    if not settings.redis_url:
        return None
    try:
        _redis_client = redis.from_url(settings.redis_url, decode_responses=True)
        _redis_client.ping()
        return _redis_client
    except Exception:
        return None


def check_rate_limit_for_key(api_key: str) -> None:
    """Allow at most RATE_LIMIT_PER_MINUTE requests per minute for a key."""
    bucket = api_key[:8]
    client = _get_redis_client()
    now = time.time()
    window_seconds = 60
    limit = settings.rate_limit_per_minute

    if client is not None:
        redis_key = f"rate:{bucket}"
        pipe = client.pipeline()
        pipe.zremrangebyscore(redis_key, 0, now - window_seconds)
        pipe.zcard(redis_key)
        _, current = pipe.execute()
        if int(current) >= limit:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded: {limit} req/min",
                headers={"Retry-After": "60"},
            )
        pipe = client.pipeline()
        pipe.zadd(redis_key, {str(now): now})
        pipe.expire(redis_key, window_seconds)
        pipe.execute()
        return

    # In-memory fallback
    dq = _windows[bucket]
    while dq and dq[0] < now - window_seconds:
        dq.popleft()
    if len(dq) >= limit:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded: {limit} req/min",
            headers={"Retry-After": "60"},
        )
    dq.append(now)
