import sqlite3
from contextlib import closing
from datetime import UTC, datetime

import pandas as pd
import pytest

from bicing_intelligence.analysis.data_loader import load_station_status
from bicing_intelligence.ingestion.storage import initialize_database


@pytest.fixture
def db_path(tmp_path):
    path = initialize_database(tmp_path)
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.executemany(
            """
            INSERT INTO station_status (
                station_id, bikes_available, docks_available, reported_at, collected_at
            ) VALUES (?, ?, ?, ?, ?)
            """,
            [
                ("1", 5, 10, "2026-12-10T10:00:00+00:00", "2026-12-10T10:15:00"),
                ("2", 0, 15, "2026-12-10T10:10:00+00:00", "2026-12-10T10:15:00"),
            ],
        )
    return path


def test_load_station_status(db_path):
    result = load_station_status(db_path).sort_values("station_id")

    assert list(result.columns) == [
        "station_id",
        "bikes_available",
        "docks_available",
        "reported_at",
        "collected_at",
    ]
    assert list(result.itertuples(index=False, name=None)) == [
        (
            "1",
            5,
            10,
            pd.Timestamp("2026-12-10 10:00", tz="UTC"),
            pd.Timestamp("2026-12-10 10:15", tz="UTC"),
        ),
        (
            "2",
            0,
            15,
            pd.Timestamp("2026-12-10 10:10", tz="UTC"),
            pd.Timestamp("2026-12-10 10:15", tz="UTC"),
        ),
    ]
    assert str(result["reported_at"].dt.tz) == "UTC"
    assert str(result["collected_at"].dt.tz) == "UTC"


@pytest.mark.parametrize(
    ("start", "end", "expected_station_ids"),
    [
        ("2026-12-10T10:10:00Z", None, ["2"]),
        (None, datetime(2026, 12, 10, 10, 0, tzinfo=UTC), ["1"]),
        ("2026-12-10T10:00:00Z", "2026-12-10T10:10:00Z", ["1", "2"]),
        ("2026-12-10T10:10:00Z", "2026-12-10T10:10:00Z", ["2"]),
    ],
    ids=["start-only", "end-only", "both-bounds", "equal-bounds"],
)
def test_load_station_status_filters_by_reported_at(
    db_path, start, end, expected_station_ids
):
    result = load_station_status(db_path, start=start, end=end)

    assert sorted(result["station_id"]) == expected_station_ids


def test_load_station_status_without_matching_rows(db_path):
    result = load_station_status(db_path, start="2026-12-11T00:00:00Z")

    assert isinstance(result, pd.DataFrame)
    assert result.empty


def test_load_station_status_rejects_reversed_range(db_path):
    with pytest.raises(ValueError, match="Start must be before or equal to end"):
        load_station_status(db_path, start="2026-12-11", end="2026-12-10")


def test_load_station_status_rejects_missing_database(tmp_path):
    db_path = tmp_path / "missing.db"

    with pytest.raises(FileNotFoundError):
        load_station_status(db_path)

    assert not db_path.exists()
