from datetime import datetime, timezone, UTC
import pandas as pd

def generate_quality_report(df: pd.DataFrame) -> dict:
    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "dataset_summary": _dataset_summary(df),
        "data_quality": _data_quality(df),
        "business_metrics": _business_metrics(df),
        "temporal_continuity": _temporal_continuity(df),
    }

def _dataset_summary(df: pd.DataFrame) -> dict:
    return {
        "total_rows": int(len(df)),
        "unique_stations": int(df["station_id"].nunique()),
        "initial_timestamp": (
            df["reported_at"].min().isoformat()
            if df["reported_at"].notna().any()
            else None
        ),
        "final_timestamp": (
            df["reported_at"].max().isoformat()
            if df["reported_at"].notna().any()
            else None
        ),
    }

def _data_quality(df: pd.DataFrame) -> dict:
    return {
        "null_per_column": df.isnull().sum().to_dict(),
        "negative_bikes_available": int(df["bikes_available"].lt(0).sum()),
        "duplicate_station_observations": int(
            df.duplicated(subset=["station_id", "reported_at"]).sum()
        ),
    }

def _business_metrics(df: pd.DataFrame) -> dict:
    bikes = df["bikes_available"].dropna()

    return {
        "average_bikes_available": (
            round(float(bikes.mean()), 2)
            if not bikes.empty else None
        ),
        "median_bikes_available": (
            float(bikes.median())
            if not bikes.empty else None
        ),
        "pct_empty_observations": (
            round(float(bikes.eq(0).mean() * 100), 2)
            if not bikes.empty else None
        ),
    }

def _temporal_continuity(df: pd.DataFrame) -> dict:
    df = df.sort_values(["station_id", "reported_at"])

    gaps = (
        df.groupby("station_id")["reported_at"]
        .diff()
        .dt.total_seconds()
        .div(60)
        .dropna()
    )

    return {
        "gap_maximum_min": (
            round(float(gaps.max()), 2)
            if not gaps.empty else None
        ),
        "gap_p95_min": (
            round(float(gaps.quantile(0.95)), 2)
            if not gaps.empty else None
        ),
    }
