import json
import sqlite3
from contextlib import closing

import pytest

from bicing_intelligence.ingestion import pipeline


@pytest.fixture
def api_response():
    return {
        "data": {
            "stations": [
                {
                    "station_id": "station1",
                    "num_bikes_available": 0,
                    "num_docks_available": 19,
                    "last_reported": 1796377403,
                },
                {
                    "station_id": "station2",
                    "num_bikes_available": 8,
                    "num_docks_available": 27,
                    "last_reported": 1796377403,
                },
            ]
        }
    }


def test_ingestion_pipeline(tmp_path, monkeypatch, api_response):
    data_dir = tmp_path / "data"
    monkeypatch.setattr(pipeline, "fetch_station_status", lambda: api_response)

    pipeline.run_ingestion(data_dir=data_dir)

    snapshots = list((data_dir / "raw").rglob("station_status_*.json"))
    assert len(snapshots) == 1, "Expected exactly one raw snapshot"
    assert json.loads(snapshots[0].read_text(encoding="utf-8")) == api_response, (
        "Snapshot content does not match API response"
    )

    db_path = data_dir / "processed" / "station_status.db"
    assert db_path.is_file(), "Database file was not created"

    with closing(sqlite3.connect(db_path)) as conn:
        result = conn.execute(
            """
            SELECT station_id, bikes_available, docks_available, reported_at
            FROM station_status
            ORDER BY station_id
            """
        ).fetchall()

    assert result == [
        ("station1", 0, 19, "2026-12-04T09:43:23+00:00"),
        ("station2", 8, 27, "2026-12-04T09:43:23+00:00"),
    ]
