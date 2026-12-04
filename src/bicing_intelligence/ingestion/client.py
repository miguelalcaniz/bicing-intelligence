import requests

STATION_STATUS_URL = (
    "https://api.citybik.es/gbfs/2/bicing/"
    "station_status.json"
)


def fetch_station_status() -> dict:
    """Retrieve the current Bicing station status."""
    response = requests.get(STATION_STATUS_URL, timeout=15)
    response.raise_for_status()
    return response.json()

