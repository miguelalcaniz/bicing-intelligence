import os
import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime

def load_station_status(
    db_path: str | Path,
    start: str | datetime | None = None,
    end: str | datetime | None = None,
) -> pd.DataFrame:
    """
    Load station status data from the SQLite database.

    Parameters:
    - db_path: str, path to the SQLite database file.
    - start: str or datetime, optional, start date for filtering (inclusive).
    - end: str or datetime, optional, end date for filtering (inclusive).

    Returns:
    - pd.DataFrame containing the station status data.
    """

    if (
        start is not None
        and end is not None
        and pd.to_datetime(start, utc=True) > pd.to_datetime(end, utc=True)
    ):
        raise ValueError("Start must be before or equal to end.")
    
    # Check if the database file exists
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"The database file {db_path} does not exist.")

    # Connect to the SQLite database in read-only mode
    conn = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)

    try:
        query = "SELECT * FROM station_status"
        params = []

        # Apply date filtering if start and/or end dates are provided
        if start is not None:
            query += " WHERE reported_at >= ?"
            params.append(pd.to_datetime(start, utc=True).isoformat())
        if end is not None:
            query += " AND reported_at <= ?" if params else " WHERE reported_at <= ?"
            params.append(pd.to_datetime(end, utc=True).isoformat())

        # Execute the query with parameters to prevent SQL injection
        df = pd.read_sql_query(query, conn, params=params)

        # Convert timestamps to UTC
        df["reported_at"] = pd.to_datetime(df["reported_at"], utc=True)
        df["collected_at"] = pd.to_datetime(df["collected_at"], utc=True)

        return df

    finally:
        conn.close()
