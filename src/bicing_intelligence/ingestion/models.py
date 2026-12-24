from dataclasses import dataclass
from datetime import UTC, datetime

import pandas as pd
from pathlib import Path


@dataclass
class StationStatus:
    """Represent the availability of a Bicing station."""

    station_id: str
    bikes_available: int
    docks_available: int
    timestamp: datetime

    def __post_init__(self) -> None:
        if self.bikes_available < 0:
            raise ValueError("Invalid number of bikes")

        if self.docks_available < 0:
            raise ValueError("Invalid number of docks")

    def is_empty(self) -> bool:
        return self.bikes_available == 0

    def is_full(self) -> bool:
        return self.docks_available == 0

    def availability_ratio(self) -> float | None:
        total = self.bikes_available + self.docks_available

        if total == 0:
            return None

        return self.bikes_available / total


def parse_station_status(data: dict) -> list[StationStatus]:
    """Parse the station status payload into a list of StationStatus objects."""
    return [
        StationStatus(
            station_id=item["station_id"],
            bikes_available=item["num_bikes_available"],
            docks_available=item["num_docks_available"],
            timestamp=datetime.fromtimestamp(item["last_reported"], tz=UTC),
        )
        for item in data["data"]["stations"]
    ]

def parse_station_status_historic(csv_path: Path) -> list[tuple]:
    """Parse the historic station status payload into a list of StationStatus objects."""
    df_historical = pd.read_csv(csv_path)
    for source, target in [
        ("last_reported", "reported_at"),
        ("last_updated", "updated_at"),
    ]:
        timestamps = pd.to_datetime(df_historical[source], unit="s", utc=True)
        df_historical[target] = timestamps.map(lambda ts: ts.isoformat())
    return list(
        df_historical[
            [
                "station_id",
                "num_bikes_available",
                "num_docks_available",
                "reported_at",
                "updated_at",
            ]
        ].itertuples(index=False, name=None)
    )



def parse_station_info(data_raw: dict) -> list[tuple]:
    
    df = pd.DataFrame(data_raw["network"]["stations"])
    df["bicing_id"] = df["extra"].map(lambda extra: int(extra["uid"]))
    station_info = df.rename(
        columns={
            "id": "citybikes_id",
            "name": "address",
        }
    )

    return list(
        station_info[
            [
                "citybikes_id",
                "bicing_id",
                "address",
                "latitude",
                "longitude",
            ]
        ].itertuples(index=False, name=None)
    )
