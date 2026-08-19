"""SQLite persistence for market-data snapshots via SQLAlchemy Core.

Timestamps are stored as UTC. SQLite keeps naive strings, so passing UTC-aware
datetimes consistently on both write and read keeps range filters correct.
"""
from __future__ import annotations

from datetime import datetime

import pandas as pd
from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    select,
)
from sqlalchemy.engine import Engine

from config import config

metadata = MetaData()

prices = Table(
    "prices",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("coin", String, nullable=False, index=True),
    Column("price_usd", Float, nullable=False),
    Column("market_cap", Float),
    Column("total_volume", Float),
    Column("ts", DateTime(timezone=True), nullable=False, index=True),
)

_engine: Engine | None = None


def get_engine() -> Engine:
    """Return a lazily-created, process-wide SQLite engine."""
    global _engine
    if _engine is None:
        _engine = create_engine(f"sqlite:///{config.db_path}", future=True)
    return _engine


def init_db() -> None:
    """Create the schema if it does not exist yet."""
    metadata.create_all(get_engine())


def save_snapshot(rows: list[dict]) -> int:
    """Persist a batch of per-coin snapshot rows; return how many were written."""
    if not rows:
        return 0
    with get_engine().begin() as conn:
        conn.execute(prices.insert(), rows)
    return len(rows)


def read_prices(coins: list[str], since: datetime | None = None) -> pd.DataFrame:
    """Load snapshots for `coins`, optionally limited to ts >= `since`, ordered by time."""
    query = select(prices).where(prices.c.coin.in_(coins))
    if since is not None:
        query = query.where(prices.c.ts >= since)
    query = query.order_by(prices.c.ts)
    with get_engine().connect() as conn:
        return pd.read_sql(query, conn, parse_dates=["ts"])
