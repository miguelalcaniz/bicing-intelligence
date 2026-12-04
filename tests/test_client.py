import pytest
import requests

from datetime import datetime, timezone
from unittest.mock import patch

from bicing_intelligence.station_model import StationStatus 
from bicing_intelligence.ingestion.client import fetch_station_status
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

    expected = datetime.fromtimestamp(
        1796119200,
        tz=timezone.utc
    )

    assert stations[0].timestamp == expected
    assert stations[0].timestamp.tzinfo == timezone.utc


# 7. Fallo de conexión

def test_connection_error():
    with patch("bicing_intelligence.ingestion.client.requests.get") as mock_get:

        mock_get.side_effect = requests.ConnectionError(
            "Connection failed"
        )

        with pytest.raises(requests.ConnectionError):
            fetch_station_status()

        mock_get.assert_called_once()