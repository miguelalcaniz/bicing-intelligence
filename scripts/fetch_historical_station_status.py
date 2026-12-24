import logging

from bicing_intelligence.ingestion.pipeline import run_ingestion_historic

# Set the resource ID and database name for the month to import.

# Example HTTP: https://opendata-ajuntament.barcelona.cat/data/es/dataset/
# estat-estacions-bicing/resource/e0e3ba71-2415-4a34-bf85-3a2acca2c72c
# Example RESOURCE_ID = "e0e3ba71-2415-4a34-bf85-3a2acca2c72c" 

RESOURCE_ID = "e0e3ba71-2415-4a34-bf85-3a2acca2c72c"
filename = "station_status_2026_11"


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    run_ingestion_historic(RESOURCE_ID, filename)


if __name__ == "__main__":
    main()
