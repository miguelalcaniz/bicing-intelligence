import logging
from datetime import datetime
from pathlib import Path

import requests

from bicing_intelligence.ingestion.client import fetch_station_status
from bicing_intelligence.ingestion.models import parse_station_status
from bicing_intelligence.ingestion.storage import (
    initialize_database,
    save_raw_snapshot,
    save_station_statuses,
)

logger = logging.getLogger(__name__)


def run_ingestion(data_dir: Path = Path("data")) -> None:
    """Fetch the current station status from the Bicing API.
    Save the raw JSON payload to a file and store the parsed station
    statuses in a SQLite database."""

    now = datetime.now()

    # 1. Fetch the raw response from the Bicing API.
    try:
        logger.info("Fetching station status...")
        data_raw = fetch_station_status()
        logger.info("Response received successfully")
    except requests.RequestException:
        logger.exception("Could not fetch station status")
        return

    # 2. Save an unchanged copy of the raw response.
    try:
        directory_raw = data_dir / "raw" / now.strftime("%Y/%m/%d")
        directory_raw.mkdir(parents=True, exist_ok=True)

        output_path = save_raw_snapshot(data_raw, directory_raw)
        logger.info("Raw snapshot saved: %s", output_path)
    except OSError:
        logger.exception("Could not save raw snapshot")
        return

    # 3. Parse, validate and save the processed station statuses.
    try:
        data = parse_station_status(data_raw)
        directory_processed = data_dir / "processed"
        directory_processed.mkdir(parents=True, exist_ok=True)
        db_path = initialize_database(directory_processed)
        save_station_statuses(db_path, data)
        logger.info("Station statuses saved successfully")
    except Exception:
        logger.exception("Could not process or save station statuses")
        return
