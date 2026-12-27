import logging

from bicing_intelligence.ingestion.pipeline import run_station_info


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    run_station_info()


if __name__ == "__main__":
    main()
