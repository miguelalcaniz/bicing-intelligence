from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from unittest.mock import MagicMock, call, patch

import py7zr
import pytest
import requests

from bicing_intelligence.ingestion.client import (
    HISTORICAL_RESOURCE_URL,
    fetch_station_status,
    fetch_statios_status_historic,
)
from bicing_intelligence.ingestion.models import parse_station_status


@pytest.fixture
def sample_payload():
    return {
        "data": {
            "stations": [
                {
                    "station_id": "123",
                    "num_bikes_available": 8,
                    "num_docks_available": 12,
                    "last_reported": 1796119200,
                }
            ]
        }
    }


# 1. Respuesta correcta
def test_valid_response(sample_payload):
    stations = parse_station_status(sample_payload)

    assert len(stations) == 1

    station = stations[0]

    assert station.station_id == "123"
    assert station.bikes_available == 8
    assert station.docks_available == 12


# 2. Varias estaciones
def test_multiple_stations(sample_payload):
    sample_payload["data"]["stations"].append(
        {
            "station_id": "456",
            "num_bikes_available": 3,
            "num_docks_available": 17,
            "last_reported": 1796119200,
        }
    )

    stations = parse_station_status(sample_payload)

    assert len(stations) == 2

    assert stations[0].station_id == "123"
    assert stations[0].bikes_available == 8
    assert stations[0].docks_available == 12

    assert stations[1].station_id == "456"
    assert stations[1].bikes_available == 3
    assert stations[1].docks_available == 17


# 3. Lista vacía
def test_empty_stations(sample_payload):
    sample_payload["data"]["stations"] = []

    stations = parse_station_status(sample_payload)

    assert stations == []


# 4. Campo obligatorio ausente
@pytest.mark.parametrize(
    "field",
    [
        "station_id",
        "num_bikes_available",
        "num_docks_available",
        "last_reported",
    ],
)
def test_missing_required_field(sample_payload, field):
    del sample_payload["data"]["stations"][0][field]

    with pytest.raises((KeyError, ValueError)):
        parse_station_status(sample_payload)


# 5. Disponibilidad negativa
@pytest.mark.parametrize(
    "field",
    [
        "num_bikes_available",
        "num_docks_available",
    ],
)
def test_negative_availability(sample_payload, field):
    sample_payload["data"]["stations"][0][field] = -1

    with pytest.raises(ValueError):
        parse_station_status(sample_payload)


# 6. Conversión de fecha a UTC
def test_timestamp_conversion(sample_payload):
    stations = parse_station_status(sample_payload)

    expected = datetime.fromtimestamp(1796119200, tz=UTC)

    assert stations[0].timestamp == expected
    assert stations[0].timestamp.tzinfo == UTC


# 7. Fallo de conexión
def test_connection_error():
    with patch("bicing_intelligence.ingestion.client.requests.get") as mock_get:
        mock_get.side_effect = requests.ConnectionError("Connection failed")

        with pytest.raises(requests.ConnectionError):
            fetch_station_status()
        mock_get.assert_called_once()


HISTORICAL_DOWNLOAD_URL = "https://example.test/stations.7z"
HISTORICAL_CSV_CONTENT = b"station_id\n123\n"


@pytest.fixture
def historical_download(tmp_path, monkeypatch, request):
    monkeypatch.chdir(tmp_path)
    archive_buffer = BytesIO()
    with py7zr.SevenZipFile(archive_buffer, mode="w") as archive:
        archive.writestr(b"Historical station status", "readme.txt")
        for name in request.param:
            archive.writestr(HISTORICAL_CSV_CONTENT, name)

    metadata_response = MagicMock()
    metadata_response.json.return_value = {"result": {"url": HISTORICAL_DOWNLOAD_URL}}
    download = MagicMock()
    archive_bytes = archive_buffer.getvalue()
    download.__enter__.return_value.iter_content.return_value = [
        archive_bytes[:10],
        archive_bytes[10:],
    ]
    with patch(
        "bicing_intelligence.ingestion.client.requests.get",
        side_effect=[metadata_response, download],
    ) as mock_get:
        yield mock_get


@pytest.mark.parametrize("historical_download", [("stations.CSV",)], indirect=True)
def test_fetch_historical_status_extracts_single_csv(historical_download):
    csv_path = fetch_statios_status_historic("historical-resource")
    output_dir = Path("data/raw/historical")

    assert csv_path == output_dir / "stations.CSV"
    assert csv_path.read_bytes() == HISTORICAL_CSV_CONTENT
    assert not (output_dir / "stations.7z").exists()
    assert historical_download.call_args_list == [
        call(HISTORICAL_RESOURCE_URL, params={"id": "historical-resource"}, timeout=60),
        call(HISTORICAL_DOWNLOAD_URL, stream=True, timeout=120),
    ]


@pytest.mark.parametrize(
    "historical_download",
    [(), ("first.csv", "second.csv")],
    ids=["no-csv", "multiple-csvs"],
    indirect=True,
)
def test_fetch_historical_status_rejects_archive_without_exactly_one_csv(
    historical_download,
):
    with pytest.raises(ValueError, match="Se esperaba un único CSV"):
        fetch_statios_status_historic("historical-resource")
