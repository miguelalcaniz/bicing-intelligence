import logging
from datetime import datetime
from pathlib import Path

import requests

from bicing_intelligence.ingestion.client import (
    fetch_station_information,
    fetch_station_status,
    fetch_statios_status_historic,
)
from bicing_intelligence.ingestion.models import (
    parse_station_info,
    parse_station_status,
    parse_station_status_historic,
)
from bicing_intelligence.ingestion.storage import (
    initialize_database,
    initialize_historic_database,
    initialize_station_info_database,
    save_raw_snapshot,
    save_station_mapping,
    save_station_status_historic,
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


def run_ingestion_historic(resource_id: str, filename: str) -> None:
    """Fetch a historical station status CSV and store it in SQLite."""
    try:
        logger.info("Fetching historical station status...")
        csv_path = fetch_statios_status_historic(resource_id)
        logger.info("Historical CSV saved: %s", csv_path)
    except Exception:
        logger.exception("Could not fetch or extract historical station status")
        return

    try:
        data = parse_station_status_historic(csv_path)
        directory_processed = Path("data/processed/historical")
        directory_processed.mkdir(parents=True, exist_ok=True)
        db_path = initialize_historic_database(directory_processed, filename)
        save_station_status_historic(db_path, data, filename)
        logger.info("Historical station statuses saved: %s", db_path)
    except Exception:
        logger.exception("Could not process or save historical station statuses")
        return


def run_station_info(data_dir: Path = Path("data")) -> None:
    """Fetch the stations info.
    Save the raw JSON payload to a file and store stations info
    in a SQLite database."""

    # 1. Fetch the raw response from the Bicing API.
    try:
        logger.info("Fetching station info...")
        data_raw = fetch_station_information()
        logger.info("Response received successfully")
    except requests.RequestException:
        logger.exception("Could not fetch station info")
        return

    # 2. Parse, validate and save the processed station info.
    try:
        data = parse_station_info(data_raw)
        directory_processed = data_dir / "processed"
        directory_processed.mkdir(parents=True, exist_ok=True)
        db_path = initialize_station_info_database(directory_processed)
        save_station_mapping(db_path, data)
        logger.info("Station info saved successfully")
    except Exception:
        logger.exception("Could not process or save station info")
        return
