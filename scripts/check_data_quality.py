import json
import logging
from datetime import UTC, datetime
from pathlib import Path

from bicing_intelligence.analysis.data_loader import load_station_status
from bicing_intelligence.analysis.quality import generate_quality_report


def main() -> None:

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    logger = logging.getLogger("Check Data Quality")

    generated_at = datetime.now(UTC)

    db_path = Path("data/processed/station_status.db")
    report_paths = [
        Path("reports/data_quality.json"),
        Path(f"reports/history/data_quality_{generated_at:%Y%m%d_%H%M_%f}.json"),
    ]

    logger.info("Loading station status data")
    df = load_station_status(db_path)
    logger.info("Loaded %s records", len(df))

    logger.info("Generating quality report")
    report = generate_quality_report(df)

    for report_path in report_paths:
        report_path.parent.mkdir(parents=True, exist_ok=True)

        with report_path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4, ensure_ascii=False)

        logger.info("Report saved to %s", report_path)


if __name__ == "__main__":
    main()
