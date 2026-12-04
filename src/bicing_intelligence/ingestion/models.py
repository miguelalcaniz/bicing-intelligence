from datetime import datetime, timezone
from bicing_intelligence.station_model import StationStatus

def parse_station_status(data: dict) -> list[StationStatus]:
    """Parse the station status payload into a list of StationStatus objects."""
    return [
        StationStatus(
            station_id=item["station_id"],
            bikes_available=item["num_bikes_available"],
            docks_available=item["num_docks_available"],
            timestamp=datetime.fromtimestamp(item["last_reported"], tz=timezone.utc),
        )
        for item in data["data"]["stations"]
    ]
    