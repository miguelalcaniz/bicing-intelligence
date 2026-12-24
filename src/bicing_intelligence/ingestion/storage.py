import json
import logging
import sqlite3
from datetime import datetime
from pathlib import Path

LOGGER = logging.getLogger(__name__)


def save_raw_snapshot(payload: dict, directory: Path) -> Path:
    """Save the raw JSON payload to a file in the specified directory."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"station_status_{timestamp}.json"
    filepath = directory / filename
    with open(filepath, "w") as f:
        json.dump(payload, f, indent=4)
    return filepath


def initialize_database(directory: Path, table_name: str = "station_status") -> Path:
    """Initialize the SQLite database and create the station_status table."""
    db_path = directory / f"{table_name}.db"
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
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
        print(f"Error initializing database {table_name}: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()
    return db_path


def initialize_historic_database(directory: Path, table_name: str) -> Path:
    """Initialize the SQLite historic database and create the station_status table.
        table_name = station_status_YYYY_MM  e.g. station_status_2026_11
        We need another function for the historic data because station_id is INT
    """
    db_path = directory / f"{table_name}.db"
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                station_id INTEGER NOT NULL CHECK (station_id >= 0),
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
        print(f"Error initializing database {table_name}: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()
    return db_path


def initialize_station_info_database(directory: Path) -> Path:
    """Initialize the SQLite database and create the station_info table."""
    db_path = directory / "station_info.db"
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS station_info (
                    citybikes_id TEXT NOT NULL,
                    bicing_id INTEGER NOT NULL CHECK (bicing_id >= 0),
                    address STRING,
                    latitude FLOAT,
                    longitude FLOAT,
                    PRIMARY KEY (citybikes_id)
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


def save_station_status_historic(db_path: Path, station_status: list[tuple], table_name: str) -> None:
    conn = sqlite3.connect(db_path)

    try:
        conn.executemany(
            f"""
            INSERT OR REPLACE INTO {table_name} (
                station_id, bikes_available, docks_available, reported_at, collected_at
            ) VALUES (?, ?, ?, ?, ?);
            """,
            station_status,
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error inserting database: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()



def save_station_mapping(db_path: Path, station_info: list[tuple]) -> None:
    """Save the station ID mapping."""
    conn = sqlite3.connect(db_path)

    try:
        conn.executemany(
            """
            INSERT OR REPLACE INTO station_info (
                citybikes_id, bicing_id, address, latitude, longitude
            ) VALUES (?, ?, ?, ?, ?);
            """,
            station_info,
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error inserting database: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()
