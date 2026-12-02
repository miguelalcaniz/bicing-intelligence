from dataclasses import dataclass
from datetime import datetime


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
