import logging
import re
from pathlib import Path

import pandas as pd

LOGGER = logging.getLogger(__name__)


def read_historical_ids(paths: list[Path]) -> set[int]:
    """Extract unique station IDs from historical CSV files."""
    station_ids: set[int] = set()

    for path in paths:
        chunks = pd.read_csv(
            path,
            usecols=["station_id"],
            dtype={"station_id": "string"},
            keep_default_na=False,
            chunksize=500_000,
        )

        for chunk in chunks:
            values = chunk["station_id"].str.strip().unique()

            for value in values:
                if not re.fullmatch(r"[0-9]+", value):
                    raise ValueError(f"Invalid historical ID {value!r} in {path}.")

                station_id = int(value)

                if station_id <= 0:
                    raise ValueError(f"Invalid historical ID {value!r} in {path}.")

                station_ids.add(station_id)

    if not station_ids:
        raise ValueError("No historical station IDs were found.")

    LOGGER.info(
        "Found %d distinct historical station IDs.",
        len(station_ids),
    )

    return station_ids
