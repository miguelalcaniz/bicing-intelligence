import json
import sqlite3
from contextlib import closing
from unittest.mock import Mock

import pytest
import requests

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


def test_ingestion_does_not_write_files_when_api_fails(tmp_path, monkeypatch, caplog):
    data_dir = tmp_path / "data"
    fetch = Mock(side_effect=requests.ConnectionError("Connection failed"))
    monkeypatch.setattr(pipeline, "fetch_station_status", fetch)

    pipeline.run_ingestion(data_dir=data_dir)

    fetch.assert_called_once_with()
    assert not data_dir.exists()
    assert "Could not fetch station status" in caplog.messages


def test_ingestion_does_not_create_database_when_snapshot_fails(
    tmp_path, monkeypatch, api_response, caplog
):
    data_dir = tmp_path / "data"
    monkeypatch.setattr(pipeline, "fetch_station_status", lambda: api_response)
    save_snapshot = Mock(side_effect=OSError("Could not write JSON"))
    monkeypatch.setattr(pipeline, "save_raw_snapshot", save_snapshot)

    pipeline.run_ingestion(data_dir=data_dir)

    save_snapshot.assert_called_once()
    assert not list((data_dir / "raw").rglob("station_status_*.json"))
    assert not (data_dir / "processed").exists()
    assert "Could not save raw snapshot" in caplog.messages


def test_ingestion_keeps_raw_snapshot_when_payload_is_invalid(
    tmp_path, monkeypatch, api_response, caplog
):
    data_dir = tmp_path / "data"
    del api_response["data"]["stations"][0]["last_reported"]
    monkeypatch.setattr(pipeline, "fetch_station_status", lambda: api_response)

    pipeline.run_ingestion(data_dir=data_dir)

    snapshots = list((data_dir / "raw").rglob("station_status_*.json"))
    assert len(snapshots) == 1
    assert json.loads(snapshots[0].read_text(encoding="utf-8")) == api_response
    assert not (data_dir / "processed").exists()
    assert "Could not process or save station statuses" in caplog.messages


def test_ingestion_station_info(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    response = {
        "network": {
            "stations": [
                {
                    "id": "citybikes-123",
                    "extra": {"uid": "123"},
                    "name": "Carrer de Mallorca, 1",
                    "latitude": 41.3851,
                    "longitude": 2.1734,
                }
            ]
        }
    }
    monkeypatch.setattr(pipeline, "fetch_station_information", lambda: response)

    pipeline.run_station_info(data_dir=data_dir)

    db_path = data_dir / "processed" / "station_info.db"
    assert db_path.is_file()
    with closing(sqlite3.connect(db_path)) as conn:
        rows = conn.execute(
            "SELECT citybikes_id, bicing_id, address, latitude, longitude "
            "FROM station_info"
        ).fetchall()

    assert rows == [("citybikes-123", 123, "Carrer de Mallorca, 1", 41.3851, 2.1734)]


def test_ingestion_historical_status(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    csv_path = tmp_path / "stations.csv"
    csv_path.write_text(
        "station_id,num_bikes_available,num_docks_available,last_reported,last_updated\n"
        "123,8,12,1796119200,1796119500\n"
        "456,3,17,1796119500,1796119800\n",
        encoding="utf-8",
    )
    fetch = Mock(return_value=csv_path)
    monkeypatch.setattr(pipeline, "fetch_statios_status_historic", fetch)

    pipeline.run_ingestion_historic("historical-resource", "station_status_2026_12")

    fetch.assert_called_once_with("historical-resource")
    db_path = tmp_path / "data/processed/historical/station_status_2026_12.db"
    assert db_path.is_file()
    with closing(sqlite3.connect(db_path)) as conn:
        rows = conn.execute(
            """
            SELECT station_id, bikes_available, docks_available, reported_at, collected_at
            FROM station_status_2026_12
            ORDER BY station_id
            """
        ).fetchall()

    assert rows == [
        (123, 8, 12, "2026-12-01T10:00:00+00:00", "2026-12-01T10:05:00+00:00"),
        (456, 3, 17, "2026-12-01T10:05:00+00:00", "2026-12-01T10:10:00+00:00"),
    ]
