from datetime import UTC, datetime

import pytest

from bicing_intelligence.ingestion.models import StationStatus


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
