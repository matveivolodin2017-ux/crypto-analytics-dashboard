"""Continuously accumulate history by scheduling periodic collection runs."""
from __future__ import annotations

import logging
from datetime import datetime, timezone

from apscheduler.schedulers.blocking import BlockingScheduler

from collector import collect
from config import config

logger = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    scheduler = BlockingScheduler(timezone="UTC")
    scheduler.add_job(
        collect,
        trigger="interval",
        minutes=config.fetch_interval_minutes,
        next_run_time=datetime.now(timezone.utc),  # collect once on startup, then on the interval
        id="collect_markets",
    )
    logger.info(
        "Scheduler started: collecting every %d minute(s). Press Ctrl+C to stop.",
        config.fetch_interval_minutes,
    )
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped.")


if __name__ == "__main__":
    main()
