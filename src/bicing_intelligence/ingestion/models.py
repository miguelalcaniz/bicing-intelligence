from datetime import UTC, datetime
from dataclasses import dataclass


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
