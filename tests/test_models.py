from datetime import UTC, datetime

import pytest

from bicing_intelligence.ingestion.models import (
    StationStatus,
    parse_station_info,
    parse_station_status_historic,
)


@pytest.fixture
def sample_station():
    return StationStatus(
        station_id="123",
        bikes_available=20,
        docks_available=5,
        timestamp=datetime.now(UTC),
    )


def test_empty_station(sample_station):

    sample_station.bikes_available = 0
    # Act
    result = sample_station.is_empty()

    # Assert
    assert result is True


def test_full_station(sample_station):
    sample_station.docks_available = 0
    # Act
    result = sample_station.is_full()

    # Assert
    assert result is True


def test_available_station(sample_station):
    full = sample_station.is_full()
    empty = sample_station.is_empty()

    # Assert
    assert full is False
    assert empty is False


def test_negative_values():
    with pytest.raises(ValueError):
        StationStatus(
            station_id="123",
            bikes_available=-1,
            docks_available=5,
            timestamp=datetime.now(UTC),
        )

    with pytest.raises(ValueError):
        StationStatus(
            station_id="123",
            bikes_available=5,
            docks_available=-1,
            timestamp=datetime.now(UTC),
        )


@pytest.fixture
def station_info_payload():
    return {
        "network": {
            "stations": [
                {
                    "id": "citybikes-123",
                    "name": "Carrer de Mallorca, 1",
                    "latitude": 41.3851,
                    "longitude": 2.1734,
                    "extra": {"uid": "123"},
                }
            ]
        }
    }


def test_parse_station_info(station_info_payload):
    stations = parse_station_info(station_info_payload)

    assert stations == [
        ("citybikes-123", 123, "Carrer de Mallorca, 1", 41.3851, 2.1734)
    ]


def test_parse_station_info_rejects_non_numeric_uid(station_info_payload):
    station_info_payload["network"]["stations"][0]["extra"]["uid"] = "invalid"

    with pytest.raises(ValueError):
        parse_station_info(station_info_payload)


def test_parse_station_status_historic(tmp_path):
    csv_path = tmp_path / "station_status.csv"
    csv_path.write_text(
        "station_id,last_updated,num_docks_available,last_reported,num_bikes_available\n"
        "123,1796119500,12,1796119200,8\n"
        "456,1796119800,17,1796119500,3\n",
        encoding="utf-8",
    )

    stations = parse_station_status_historic(csv_path)

    assert stations == [
        (123, 8, 12, "2026-12-01T10:00:00+00:00", "2026-12-01T10:05:00+00:00"),
        (456, 3, 17, "2026-12-01T10:05:00+00:00", "2026-12-01T10:10:00+00:00"),
    ]
