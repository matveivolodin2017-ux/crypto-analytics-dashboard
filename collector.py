"""Fetch current market data from CoinGecko and store a snapshot.

Run once with `python collector.py`, or repeatedly via scheduler.py.
"""
from __future__ import annotations

import logging
import sys
from datetime import datetime, timezone

import requests

from config import config
from db import init_db, save_snapshot

logger = logging.getLogger(__name__)

REQUEST_TIMEOUT_SECONDS = 30


def fetch_markets(coins: list[str]) -> list[dict]:
    """Return CoinGecko /coins/markets data for the requested coins."""
    response = requests.get(
        f"{config.coingecko_base_url}/coins/markets",
        params={
            "vs_currency": "usd",
            "ids": ",".join(coins),
            "order": "market_cap_desc",
            "per_page": len(coins),
            "page": 1,
        },
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()


def build_snapshot(markets: list[dict], ts: datetime) -> list[dict]:
    return [
        {
            "coin": item["id"],
            "price_usd": item["current_price"],
            "market_cap": item.get("market_cap"),
            "total_volume": item.get("total_volume"),
            "ts": ts,
        }
        for item in markets
    ]


def collect() -> int:
    """Run one fetch-and-store cycle; return the number of stored rows."""
    init_db()
    markets = fetch_markets(config.coins)
    stored = save_snapshot(build_snapshot(markets, datetime.now(timezone.utc)))
    logger.info("Stored %d snapshot(s) for: %s", stored, ", ".join(config.coins))
    return stored


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        collect()
    except requests.RequestException as exc:
        logger.error("Failed to fetch market data: %s", exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
