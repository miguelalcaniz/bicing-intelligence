import json
from datetime import datetime
from pathlib import Path


def save_raw_snapshot(payload: dict, directory: Path) -> Path:
    """Save the raw JSON payload to a file in the specified directory."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"station_status_{timestamp}.json"
    filepath = directory / filename
    with open(filepath, "w") as f:
        json.dump(payload, f, indent=4)
    return filepath
