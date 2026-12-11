import json
import sqlite3
from datetime import datetime
from pathlib import Path


def save_raw_snapshot(payload: dict, directory: Path) -> Path:
    """Save the raw JSON payload to a file in the specified directory."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"station_status_{timestamp}.json"
    filepath = directory / filename
    with open(filepath, "w") as f:
        json.dump(payload, f, indent=4)
    return filepath


def initialize_database(directory: Path) -> Path:
    """Initialize the SQLite database and create the station_status table."""
    db_path = directory / "station_status.db"
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS station_status (
                station_id TEXT NOT NULL,
                bikes_available INTEGER NOT NULL CHECK (bikes_available >= 0),
                docks_available INTEGER NOT NULL CHECK (docks_available >= 0),
                reported_at TEXT NOT NULL,
                collected_at TEXT NOT NULL,
                PRIMARY KEY (station_id, reported_at)
            );
            """
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error initializing database: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()
    return db_path


def save_station_statuses(db_path: Path, statuses: list):
    conn = sqlite3.connect(db_path)
    collected_at = datetime.now()
    rows = [
        (
            status.station_id,
            status.bikes_available,
            status.docks_available,
            status.timestamp.isoformat(),
            collected_at.isoformat(),
        )
        for status in statuses
    ]

    try:
        conn.executemany(
            """
            INSERT OR REPLACE INTO station_status (
                station_id, bikes_available, docks_available, reported_at, collected_at
            ) VALUES (?, ?, ?, ?, ?);
            """,
            rows,
        )
        conn.commit()
    finally:
        conn.close()
