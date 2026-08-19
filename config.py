"""Application configuration loaded from environment variables."""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

DEFAULT_BASE_URL = "https://api.coingecko.com/api/v3"
DEFAULT_COINS = "bitcoin,ethereum,solana"


def _parse_coins(raw: str) -> list[str]:
    return [coin.strip().lower() for coin in raw.split(",") if coin.strip()]


@dataclass(frozen=True)
class Config:
    """Runtime settings sourced from the environment."""

    coingecko_base_url: str
    coins: list[str]
    db_path: str
    fetch_interval_minutes: int


def load_config() -> Config:
    return Config(
        coingecko_base_url=os.getenv("COINGECKO_BASE_URL", DEFAULT_BASE_URL).rstrip("/"),
        coins=_parse_coins(os.getenv("COINS", DEFAULT_COINS)),
        db_path=os.getenv("DB_PATH", "crypto.db"),
        fetch_interval_minutes=int(os.getenv("FETCH_INTERVAL_MINUTES", "15")),
    )


config = load_config()
