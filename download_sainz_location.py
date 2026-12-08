"""Download Carlos Sainz's position telemetry for the saved 2023 Monza Q3 lap."""

import json
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen


INPUT_FILE = Path("data/sainz_monza_2023_q3_fastest_lap.json")
OUTPUT_FILE = Path("data/sainz_monza_2023_q3_fastest_lap_location.json")
BASE_URL = "https://api.openf1.org/v1/location"


def main():
    with INPUT_FILE.open(encoding="utf-8") as file:
        car_data = json.load(file)

    start = datetime.fromisoformat(car_data[0]["date"])
    end = datetime.fromisoformat(car_data[-1]["date"])
    parameters = {
        "session_key": 9153,
        "driver_number": 55,
        "date>": start.isoformat(),
        "date<": end.isoformat(),
    }

    with urlopen(f"{BASE_URL}?{urlencode(parameters)}") as response:
        location_data = json.load(response)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(location_data, file, indent=2)

    print(f"Saved {len(location_data)} location samples to {OUTPUT_FILE}.")


if __name__ == "__main__":
    main()
