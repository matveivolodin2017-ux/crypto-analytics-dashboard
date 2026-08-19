"""Streamlit dashboard for exploring collected crypto market data."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pandas as pd
import plotly.express as px
import streamlit as st

from config import config
from db import init_db, read_prices

PERIOD_OPTIONS: dict[str, timedelta | None] = {
    "Last 24 hours": timedelta(hours=24),
    "Last 7 days": timedelta(days=7),
    "Last 30 days": timedelta(days=30),
    "All time": None,
}


@st.cache_data(ttl=60)
def load_prices(coins: tuple[str, ...], since: datetime | None) -> pd.DataFrame:
    return read_prices(list(coins), since=since)


def period_start(period: str) -> datetime | None:
    delta = PERIOD_OPTIONS[period]
    return None if delta is None else datetime.now(timezone.utc) - delta


def render_metrics(df: pd.DataFrame, coins: list[str]) -> None:
    for column, coin in zip(st.columns(len(coins)), coins):
        coin_df = df[df["coin"] == coin]
        with column:
            if coin_df.empty:
                st.metric(coin, "no data")
                continue
            first = coin_df["price_usd"].iloc[0]
            last = coin_df["price_usd"].iloc[-1]
            change = ((last - first) / first * 100) if first else 0.0
            st.metric(coin, f"${last:,.2f}", f"{change:+.2f}%")
            st.caption(
                f"min ${coin_df['price_usd'].min():,.2f} | "
                f"max ${coin_df['price_usd'].max():,.2f} | "
                f"avg ${coin_df['price_usd'].mean():,.2f}"
            )


def main() -> None:
    st.set_page_config(page_title="Crypto Analytics Dashboard", layout="wide")
    init_db()

    st.title("Crypto Analytics Dashboard")

    with st.sidebar:
        st.header("Filters")
        coins = st.multiselect("Coins", options=config.coins, default=config.coins)
        period = st.selectbox("Period", options=list(PERIOD_OPTIONS), index=1)

    if not coins:
        st.info("Select at least one coin to see analytics.")
        return

    df = load_prices(tuple(coins), period_start(period))
    if df.empty:
        st.warning("No snapshots stored yet. Run `python collector.py` a few times (or start scheduler.py) first.")
        return

    render_metrics(df, coins)

    fig = px.line(
        df,
        x="ts",
        y="price_usd",
        color="coin",
        labels={"ts": "Time (UTC)", "price_usd": "Price, USD", "coin": "Coin"},
        title="Price dynamics",
    )
    fig.update_layout(hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Latest snapshots")
    latest = df.sort_values("ts", ascending=False).head(50)
    st.dataframe(latest, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
