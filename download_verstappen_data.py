"""Download Max Verstappen's fastest lap from 2023 Monza qualifying.

The script uses OpenF1's public API and saves the telemetry locally so the
analysis remains reproducible after download.
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen


BASE_URL = "https://api.openf1.org/v1"
SESSION_KEY = 9153  # 2023 Italian Grand Prix qualifying
DRIVER_NUMBER = 1  # Max Verstappen
OUTPUT_FILE = Path("data/verstappen_monza_2023_q3_fastest_lap.json")


def get_json(endpoint, parameters):
    url = f"{BASE_URL}/{endpoint}?{urlencode(parameters)}"
    with urlopen(url) as response:
        return json.load(response)


def main():
    laps = get_json("laps", {"session_key": SESSION_KEY, "driver_number": DRIVER_NUMBER})
    valid_laps = [lap for lap in laps if lap.get("lap_duration") and not lap.get("is_pit_out_lap")]
    fastest_lap = min(valid_laps, key=lambda lap: lap["lap_duration"])

    start = datetime.fromisoformat(fastest_lap["date_start"])
    end = start + timedelta(seconds=fastest_lap["lap_duration"])
    telemetry = get_json(
        "car_data",
        {
            "session_key": SESSION_KEY,
            "driver_number": DRIVER_NUMBER,
            # OpenF1's filter syntax uses the comparison symbol in the key.
            # Strict bounds also avoid an API 404 when a boundary has no sample.
            "date>": start.isoformat(),
            "date<": end.isoformat(),
        },
    )

    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(telemetry, file, indent=2)

    print(f"Saved {len(telemetry)} telemetry samples to {OUTPUT_FILE}.")
    print(f"Fastest lap: {fastest_lap['lap_duration']:.3f} s (lap {fastest_lap['lap_number']}).")


if __name__ == "__main__":
    main()
