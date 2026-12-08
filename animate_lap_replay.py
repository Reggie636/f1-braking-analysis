"""Create a synchronized replay of Sainz and Verstappen's fastest Monza Q3 laps.

The replay aligns each driver by lap percentage for comparison. It does not
represent two cars occupying the circuit at the same real-world time.
"""

import json
from bisect import bisect_left
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter


DATA = Path("data")
RESULTS = Path("results")
FILES = {
    "Carlos Sainz": (DATA / "sainz_monza_2023_q3_fastest_lap.json", DATA / "sainz_monza_2023_q3_fastest_lap_location.json", "o"),
    "Max Verstappen": (DATA / "verstappen_monza_2023_q3_fastest_lap.json", DATA / "verstappen_monza_2023_q3_fastest_lap_location.json", "s"),
}


def read_json(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def prepare_driver(car_file, location_file, marker):
    """Normalize position and car telemetry to progress through one lap."""
    car = read_json(car_file)
    location = read_json(location_file)
    for sample in car:
        sample["time"] = datetime.fromisoformat(sample["date"])
    for sample in location:
        sample["time"] = datetime.fromisoformat(sample["date"])
    car.sort(key=lambda sample: sample["time"])
    location.sort(key=lambda sample: sample["time"])

    car_start, car_end = car[0]["time"], car[-1]["time"]
    location_start, location_end = location[0]["time"], location[-1]["time"]
    car_progress = np.array([(sample["time"] - car_start).total_seconds() / (car_end - car_start).total_seconds() for sample in car])
    location_progress = np.array([(point["time"] - location_start).total_seconds() / (location_end - location_start).total_seconds() for point in location])
    return {
        "car": car,
        "car_progress": car_progress,
        "location_progress": location_progress,
        "x": np.array([point["x"] for point in location]),
        "y": np.array([point["y"] for point in location]),
        "marker": marker,
    }


def car_state(driver, progress):
    """Interpolate position and speed; use the nearest brake and gear sample."""
    x = np.interp(progress, driver["location_progress"], driver["x"])
    y = np.interp(progress, driver["location_progress"], driver["y"])
    speed = np.interp(progress, driver["car_progress"], [sample["speed"] for sample in driver["car"]])
    right = bisect_left(driver["car_progress"], progress)
    index = min(max(right, 0), len(driver["car"]) - 1)
    sample = driver["car"][index]
    return x, y, speed, sample["brake"] == 100, sample["n_gear"]


def main():
    RESULTS.mkdir(exist_ok=True)
    drivers = {name: prepare_driver(*values) for name, values in FILES.items()}
    track_x = drivers["Carlos Sainz"]["x"]
    track_y = drivers["Carlos Sainz"]["y"]

    figure, axis = plt.subplots(figsize=(8, 7))
    axis.plot(track_x, track_y, color="lightgray", linewidth=3, zorder=1)
    axis.set_aspect("equal", adjustable="box")
    axis.set_axis_off()
    axis.set_title("Monza Telemetry Replay: Laps Synchronized by Completion (%)", fontsize=13)
    axis.text(0.5, 0.02, "Red = braking on | Green = braking off | Shapes identify drivers", transform=axis.transAxes, ha="center")

    artists = {}
    for name, driver in drivers.items():
        marker, = axis.plot([], [], marker=driver["marker"], markersize=11, markeredgecolor="white", markeredgewidth=1.5, linestyle="", label=name, zorder=3)
        label = axis.text(0.02, 0.96 if name == "Carlos Sainz" else 0.90, "", transform=axis.transAxes, va="top", fontsize=10, bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "none"})
        artists[name] = (marker, label)
    axis.legend(loc="lower right")

    def update(frame):
        progress = frame / 179
        for name, driver in drivers.items():
            x, y, speed, brake_on, gear = car_state(driver, progress)
            marker, label = artists[name]
            marker.set_data([x], [y])
            marker.set_color("crimson" if brake_on else "forestgreen")
            label.set_text(f"{name}: {speed:.0f} km/h | Gear {gear} | {'BRAKE' if brake_on else 'THROTTLE/COAST'}")
        return [artist for pair in artists.values() for artist in pair]

    animation = FuncAnimation(figure, update, frames=180, interval=50, blit=False)
    animation.save(RESULTS / "sainz_vs_verstappen_lap_replay.gif", writer=PillowWriter(fps=20), dpi=110)
    plt.close(figure)
    print("Created results/sainz_vs_verstappen_lap_replay.gif")


if __name__ == "__main__":
    main()
