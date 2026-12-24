import logging
from pathlib import Path

import py7zr
import requests

LOGGER = logging.getLogger(__name__)

STATION_STATUS_URL = "https://api.citybik.es/gbfs/2/bicing/station_status.json"

STATION_INFO_URL = (
    "https://api.citybik.es/v2/networks/bicing"
)

HISTORICAL_RESOURCE_URL = (
    "https://opendata-ajuntament.barcelona.cat/data/api/3/action/resource_show"
)


def fetch_station_status() -> dict:
    """Retrieve the current Bicing stations status."""
    response = requests.get(STATION_STATUS_URL, timeout=15)
    response.raise_for_status()
    return response.json()


def fetch_station_information() -> dict:
    """Retrieve the Bicing stations status information."""
    response = requests.get(STATION_INFO_URL, timeout=15)
    response.raise_for_status()

    return response.json()


def fetch_statios_status_historic(resource_id: str) -> Path:
    """Download and extract the historical resource, returning the CSV path."""
    response = requests.get(
        HISTORICAL_RESOURCE_URL, params={"id": resource_id}, timeout=60
    )
    response.raise_for_status()
    download_url = response.json()["result"]["url"]

    output_dir = Path("data/raw/historical")
    output_dir.mkdir(parents=True, exist_ok=True)
    archive_path = output_dir / download_url.split("/")[-1]

    with requests.get(download_url, stream=True, timeout=120) as response:
        response.raise_for_status()
        with archive_path.open("wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                file.write(chunk)

    with py7zr.SevenZipFile(archive_path, mode="r") as archive:
        csv_members = [
            name for name in archive.getnames()
            if Path(name).suffix.lower() == ".csv"
        ]
        if len(csv_members) != 1:
            raise ValueError(f"Se esperaba un único CSV en el .7z: {csv_members}")

        csv_path = output_dir / csv_members[0]
        archive.extractall(path=output_dir)

    archive_path.unlink()
    return csv_path
