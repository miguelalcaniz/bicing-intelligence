from datetime import UTC, datetime

import pandas as pd
import pytest

from bicing_intelligence.analysis.quality import (
    _business_metrics,
    _data_quality,
    _dataset_summary,
    _temporal_continuity,
    generate_quality_report,
)


@pytest.fixture
def df():
    return pd.DataFrame(
        {
            "station_id": ["1", "1", "1"],
            "reported_at": pd.to_datetime(
                [
                    "2026-12-10 10:00",
                    "2026-12-10 10:05",
                    "2026-12-10 10:30",
                ],
                utc=True,
            ),
            "collected_at": pd.to_datetime(
                [
                    "2026-12-10 10:00",
                    "2026-12-10 10:05",
                    "2026-12-10 10:30",
                ],
                utc=True,
            ),
            "bikes_available": [5, 4, 3],
            "docks_available": [10, 11, 12],
        }
    )


# DATASET SUMMARY


def test_dataset_summary(df):
    summ = _dataset_summary(df)

    assert summ["total_rows"] == 3
    assert summ["unique_stations"] == 1
    assert summ["initial_timestamp"] == "2026-12-10T10:00:00+00:00"
    assert summ["final_timestamp"] == "2026-12-10T10:30:00+00:00"


def test_dataset_summary_empty(df):
    summ = _dataset_summary(df.iloc[0:0])

    assert summ["total_rows"] == 0
    assert summ["unique_stations"] == 0
    assert summ["initial_timestamp"] is None
    assert summ["final_timestamp"] is None


# DATA QUALITY


def test_data_quality(df):
    quality = _data_quality(df)

    assert quality["null_per_column"] == {
        "station_id": 0,
        "reported_at": 0,
        "collected_at": 0,
        "bikes_available": 0,
        "docks_available": 0,
    }
    assert quality["negative_bikes_available"] == 0
    assert quality["duplicate_station_observations"] == 0


def test_data_quality_with_errors(df):
    df.loc[0, "bikes_available"] = -1
    df.loc[1, "bikes_available"] = None
    df.loc[2, "reported_at"] = df.loc[0, "reported_at"]

    quality = _data_quality(df)

    assert quality["null_per_column"]["bikes_available"] == 1
    assert quality["negative_bikes_available"] == 1
    assert quality["duplicate_station_observations"] == 1


# BUSINESS METRICS


def test_business_metrics(df):
    metrics = _business_metrics(df)

    assert metrics["average_bikes_available"] == 4.0
    assert metrics["median_bikes_available"] == 4.0
    assert metrics["pct_empty_observations"] == 0.0


def test_business_metrics_with_empty_observations(df):
    df["bikes_available"] = [0, 4, 5]

    metrics = _business_metrics(df)

    assert metrics["average_bikes_available"] == 3.0
    assert metrics["median_bikes_available"] == 4.0
    assert metrics["pct_empty_observations"] == 33.33


def test_business_metrics_with_null_values(df):
    df["bikes_available"] = [0, 4, None]

    metrics = _business_metrics(df)

    assert metrics["average_bikes_available"] == 2.0
    assert metrics["median_bikes_available"] == 2.0
    assert metrics["pct_empty_observations"] == 50.0


def test_business_metrics_without_valid_values(df):
    df["bikes_available"] = None

    metrics = _business_metrics(df)

    assert metrics["average_bikes_available"] is None
    assert metrics["median_bikes_available"] is None
    assert metrics["pct_empty_observations"] is None


# TEMPORAL CONTINUITY


def test_temporal_continuity(df):
    metrics = _temporal_continuity(df)

    assert metrics["gap_maximum_min"] == 25.0
    assert metrics["gap_p95_min"] == 24.0


def test_temporal_continuity_unsorted(df):
    df = df.iloc[[2, 0, 1]]

    metrics = _temporal_continuity(df)

    assert metrics["gap_maximum_min"] == 25.0
    assert metrics["gap_p95_min"] == 24.0


def test_temporal_continuity_multiple_stations(df):
    df["station_id"] = ["1", "1", "2"]

    metrics = _temporal_continuity(df)

    assert metrics["gap_maximum_min"] == 5.0
    assert metrics["gap_p95_min"] == 5.0


def test_temporal_continuity_without_gaps(df):
    df["station_id"] = ["1", "2", "3"]

    metrics = _temporal_continuity(df)

    assert metrics["gap_maximum_min"] is None
    assert metrics["gap_p95_min"] is None


# QUALITY REPORT


def test_generate_quality_report(df):
    report = generate_quality_report(df)

    assert set(report) == {
        "generated_at",
        "dataset_summary",
        "data_quality",
        "business_metrics",
        "temporal_continuity",
    }

    assert report["dataset_summary"] == _dataset_summary(df)
    assert report["data_quality"] == _data_quality(df)
    assert report["business_metrics"] == _business_metrics(df)
    assert report["temporal_continuity"] == _temporal_continuity(df)

    generated_at = datetime.fromisoformat(report["generated_at"])

    assert generated_at.tzinfo == UTC
