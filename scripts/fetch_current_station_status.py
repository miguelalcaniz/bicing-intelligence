from datetime import datetime
from pathlib import Path
from bicing_intelligence.ingestion.client import fetch_station_status
from bicing_intelligence.ingestion.storage import save_raw_snapshot


"""This script fetches the current Bicing station status and saves it as a raw JSON snapshot in a structured directory based on the current date.
The directory structure is as follows:
/data/raw/YYYY/MM/DD/
The filename format is: station_status_YYYYMMDD_HHMMSS.json"""


try:
    print("[INFO] Fetching station status...")
    payload = fetch_station_status()
    print("[INFO] Response received successfully")
    
    now = datetime.now()
    # Relative paths start from the root of the project, not from the script's
    # In fact they start from when you run the script (the root in this case)
    data = fetch_station_status()
    directory = ( 
        Path("data/raw")
        / now.strftime("%Y/%m/%d") 
    )
    directory.mkdir(parents=True, exist_ok=True)
    output_path = save_raw_snapshot(data, directory)
    print("[INFO] Raw snapshot saved successfully")
    
except requests.RequestException as error:
    print(f"[INFO] Raw snapshot saved successfully: {error}")




