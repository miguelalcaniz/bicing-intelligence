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

"""This file fetches the current station status from the Bicing API, 
saves the raw JSON payload to a file, and stores the parsed station 
statuses in a SQLite database."""

def main() -> None:
    now = datetime.now()

    try:
        print("[INFO] Fetching station status...")
        data_raw = fetch_station_status()
        print("[INFO] Response received successfully")
    except requests.RequestException as error:
        print(f"[ERROR] Could not fetch station status: {error}")
        return

    try:
        directory_raw = Path("data/raw") / now.strftime("%Y/%m/%d")
        directory_raw.mkdir(parents=True, exist_ok=True)

        output_path = save_raw_snapshot(data_raw, directory_raw)
        print(f"[INFO] Raw snapshot saved: {output_path}")
    except OSError as error:
        print(f"[ERROR] Could not save raw snapshot: {error}")
        return

    try:
        data = parse_station_status(data_raw)
        directory_processed = Path("data/processed")
        db_path = initialize_database(directory_processed)
        save_station_statuses(db_path, data)
        print("[INFO] Station statuses saved successfully")
    except Exception as error:
        print(f"[ERROR] Could not process or save station statuses: {error}")
        return

if __name__ == "__main__":
    main()