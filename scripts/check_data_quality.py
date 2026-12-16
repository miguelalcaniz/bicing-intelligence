import logging
import json
from pathlib import Path
from datetime import datetime, UTC

from bicing_intelligence.analysis.data_loader import load_station_status
from bicing_intelligence.analysis.quality import generate_quality_report


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    generated_at = datetime.now(UTC)

    db_path = Path("data/processed/station_status.db")
    report_paths = [
        Path("reports/data_quality.json"),
        Path(
            "reports/history/"
            f"data_quality_{generated_at:%Y%m%d_%H%M_%f}.json"
        ),
    ]

    logging.info("Loading station status data")
    df = load_station_status(db_path)
    logging.info("Loaded %s records", len(df))

    logging.info("Generating quality report")
    report = generate_quality_report(df)

    for report_path in report_paths:
        report_path.parent.mkdir(parents=True, exist_ok=True)

        with report_path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4, ensure_ascii=False)

        logging.info("Report saved to %s", report_path)
    

if __name__ == "__main__":
    main()
