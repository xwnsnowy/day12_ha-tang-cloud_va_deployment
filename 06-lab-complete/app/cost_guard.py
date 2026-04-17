"""Daily budget guard with Redis backend and in-memory fallback."""

import time

from fastapi import HTTPException
import redis

from app.config import settings


PRICE_PER_1K_INPUT = 0.00015
PRICE_PER_1K_OUTPUT = 0.0006

_redis_client = None
_daily_cost = 0.0
_cost_reset_day = time.strftime("%Y-%m-%d")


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


def _estimate_cost(input_tokens: int, output_tokens: int) -> float:
    return (input_tokens / 1000) * PRICE_PER_1K_INPUT + (
        output_tokens / 1000
    ) * PRICE_PER_1K_OUTPUT


def check_and_record_cost(input_tokens: int, output_tokens: int) -> None:
    """Block calls when daily budget is exhausted, then record current usage."""
    global _daily_cost, _cost_reset_day
    today = time.strftime("%Y-%m-%d")
    cost = _estimate_cost(input_tokens, output_tokens)
    client = _get_redis_client()

    if client is not None:
        key = f"budget:daily:{today}"
        current = float(client.get(key) or 0.0)
        if current >= settings.daily_budget_usd:
            raise HTTPException(503, "Daily budget exhausted. Try tomorrow.")
        client.incrbyfloat(key, cost)
        client.expire(key, 2 * 24 * 3600)
        return

    # In-memory fallback
    if today != _cost_reset_day:
        _daily_cost = 0.0
        _cost_reset_day = today
    if _daily_cost >= settings.daily_budget_usd:
        raise HTTPException(503, "Daily budget exhausted. Try tomorrow.")
    _daily_cost += cost


def get_budget_metrics() -> dict:
    """Return budget snapshot for metrics endpoint."""
    today = time.strftime("%Y-%m-%d")
    client = _get_redis_client()

    if client is not None:
        current = float(client.get(f"budget:daily:{today}") or 0.0)
    else:
        current = _daily_cost

    pct = 0.0
    if settings.daily_budget_usd > 0:
        pct = round((current / settings.daily_budget_usd) * 100, 1)

    return {
        "daily_cost_usd": round(current, 6),
        "daily_budget_usd": settings.daily_budget_usd,
        "budget_used_pct": pct,
    }
