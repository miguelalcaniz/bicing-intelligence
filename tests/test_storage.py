import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from bicing_intelligence.ingestion.models import StationStatus
from bicing_intelligence.ingestion.storage import (
    initialize_database,
    save_station_statuses,
)


@pytest.fixture
def db_path(tmp_path):
    """Create an isolated temporary database for each test."""
    return initialize_database(tmp_path)


@pytest.fixture
def sample_status():
    """Create a valid station status for testing."""
    return StationStatus(
        station_id="123",
        bikes_available=10,
        docks_available=5,
        timestamp=datetime(2026, 12, 11, 10, 0, tzinfo=UTC),
    )


def test_initialize_database(db_path):
    """Check that the database and table are created correctly."""
    assert db_path.exists()

    with sqlite3.connect(db_path) as conn:
        columns = conn.execute(
            "PRAGMA table_info(station_status)"
        ).fetchall()

    assert [column[1] for column in columns] == [
        "station_id",
        "bikes_available",
        "docks_available",
        "reported_at",
        "collected_at",
    ]


def test_save_single_status(db_path, sample_status):
    """Check that a single observation is stored correctly."""
    save_station_statuses(db_path, [sample_status])

    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM station_status
            """
        ).fetchall()

    assert len(rows) == 1
    assert rows[0][0] == sample_status.station_id
    assert rows[0][1] == sample_status.bikes_available
    assert rows[0][2] == sample_status.docks_available
    assert rows[0][3] == sample_status.timestamp.isoformat()
    assert datetime.fromisoformat(rows[0][4])


def test_save_multiple_statuses(db_path, sample_status):
    """Check that multiple observations are stored."""
    statuses = [
        sample_status,
        StationStatus(
            station_id="456",
            bikes_available=8,
            docks_available=12,
            timestamp=sample_status.timestamp,
        ),
        StationStatus(
            station_id="789",
            bikes_available=3,
            docks_available=17,
            timestamp=sample_status.timestamp,
        ),
    ]

    save_station_statuses(db_path, statuses)

    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            "SELECT station_id FROM station_status"
        ).fetchall()

    assert len(rows) == 3
    assert {row[0] for row in rows} == {"123", "456", "789"}


def test_duplicate_status(db_path, sample_status):
    """Check uniqueness based on station_id and reported_at."""
    duplicate_status = StationStatus(
        station_id=sample_status.station_id,
        bikes_available=20,
        docks_available=3,
        timestamp=sample_status.timestamp,
    )

    save_station_statuses(db_path, [sample_status])
    save_station_statuses(db_path, [duplicate_status])

    with sqlite3.connect(db_path) as conn:
        count = conn.execute(
            """
            SELECT COUNT(*)
            FROM station_status
            WHERE station_id = ? AND reported_at = ?
            """,
            (
                sample_status.station_id,
                sample_status.timestamp.isoformat(),
            ),
        ).fetchone()[0]

    assert count == 1


def test_same_station_different_timestamp(db_path, sample_status):
    """Check that historical observations are preserved."""
    second_status = StationStatus(
        station_id=sample_status.station_id,
        bikes_available=8,
        docks_available=7,
        timestamp=sample_status.timestamp + timedelta(minutes=5),
    )

    save_station_statuses(db_path, [sample_status])
    save_station_statuses(db_path, [second_status])

    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT reported_at, bikes_available
            FROM station_status
            WHERE station_id = ?
            ORDER BY reported_at
            """,
            (sample_status.station_id,),
        ).fetchall()

    assert len(rows) == 2
    assert rows[0] == (sample_status.timestamp.isoformat(), 10)
    assert rows[1] == (second_status.timestamp.isoformat(), 8)


def test_save_empty_list(db_path):
    """Check that an empty collection is handled correctly."""
    save_station_statuses(db_path, [])

    with sqlite3.connect(db_path) as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM station_status"
        ).fetchone()[0]

    assert count == 0


def test_persistence(db_path, sample_status):
    """Check that data persists after closing the connection."""
    save_station_statuses(db_path, [sample_status])

    reopened_db_path = initialize_database(db_path.parent)

    assert reopened_db_path == db_path

    with sqlite3.connect(reopened_db_path) as conn:
        rows = conn.execute(
            """
            SELECT station_id, bikes_available,
                   docks_available, reported_at
            FROM station_status
            """
        ).fetchall()

    assert rows == [
        (
            sample_status.station_id,
            sample_status.bikes_available,
            sample_status.docks_available,
            sample_status.timestamp.isoformat(),
        )
    ]
    
def test_update_collected_at(db_path, sample_status):
    """Check that duplicate observations update collected_at."""
    save_station_statuses(db_path, [sample_status])

    with sqlite3.connect(db_path) as conn:
        first_collected_at = conn.execute(
            """
            SELECT collected_at
            FROM station_status
            WHERE station_id = ? AND reported_at = ?
            """,
            (
                sample_status.station_id,
                sample_status.timestamp.isoformat(),
            ),
        ).fetchone()[0]

    save_station_statuses(db_path, [sample_status])
    save_station_statuses(db_path, [sample_status])

    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT collected_at
            FROM station_status
            WHERE station_id = ? AND reported_at = ?
            """,
            (
                sample_status.station_id,
                sample_status.timestamp.isoformat(),
            ),
        ).fetchall()

    assert len(rows) == 1
    assert datetime.fromisoformat(rows[0][0]) > datetime.fromisoformat(
        first_collected_at
    )