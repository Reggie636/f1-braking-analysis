"""Extended F1 braking analysis for the 2023 Monza qualifying session.

Run after downloading the comparison data:
    py extended_analysis.py
"""

import csv
import json
from bisect import bisect_left
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


DATA_FOLDER = Path("data")
RESULTS_FOLDER = Path("results")
SAINZ_FILE = DATA_FOLDER / "sainz_monza_2023_q3_fastest_lap.json"
VERSTAPPEN_FILE = DATA_FOLDER / "verstappen_monza_2023_q3_fastest_lap.json"
LOCATION_FILE = DATA_FOLDER / "sainz_monza_2023_q3_fastest_lap_location.json"
CAR_MASS_KG = 798.0  # 2023 minimum car-plus-driver mass; fuel is excluded.
G = 9.80665


def load_lap(path):
    """Load telemetry, calculate elapsed time, and numerically integrate distance."""
    with path.open(encoding="utf-8") as file:
        samples = json.load(file)
    if not samples:
        raise ValueError(f"No telemetry samples found in {path}")

    for sample in samples:
        sample["timestamp"] = datetime.fromisoformat(sample["date"])
    samples.sort(key=lambda sample: sample["timestamp"])

    start_time = samples[0]["timestamp"]
    distance_m = 0.0
    samples[0]["time_s"] = 0.0
    samples[0]["distance_m"] = 0.0
    for previous, current in zip(samples, samples[1:]):
        current["time_s"] = (current["timestamp"] - start_time).total_seconds()
        dt = current["time_s"] - previous["time_s"]
        average_speed_m_s = (previous["speed"] + current["speed"]) / 2 / 3.6
        distance_m += average_speed_m_s * dt  # trapezoidal numerical integration
        current["distance_m"] = distance_m
    return samples


def braking_events(samples):
    """Find continuous brake-on intervals and calculate event-level physics values."""
    events = []
    index = 0
    while index < len(samples):
        if samples[index]["brake"] != 100:
            index += 1
            continue

        first = index
        while index + 1 < len(samples) and samples[index + 1]["brake"] == 100:
            index += 1
        last = index
        start, end = samples[first], samples[last]
        duration_s = end["time_s"] - start["time_s"]

        if duration_s > 0:  # omit one-sample brake signals
            v_start = start["speed"] / 3.6
            v_end = end["speed"] / 3.6
            deceleration = (v_start - v_end) / duration_s
            energy_loss_mj = 0.5 * CAR_MASS_KG * (v_start**2 - v_end**2) / 1_000_000
            braking_distance_m = end["distance_m"] - start["distance_m"]
            events.append(
                {
                    "event": len(events) + 1,
                    "start_time_s": round(start["time_s"], 2),
                    "end_time_s": round(end["time_s"], 2),
                    "duration_s": round(duration_s, 2),
                    "speed_start_kmh": start["speed"],
                    "speed_end_kmh": end["speed"],
                    "braking_distance_m": round(braking_distance_m, 1),
                    "average_deceleration_m_s2": round(deceleration, 2),
                    "average_deceleration_g": round(deceleration / G, 2),
                    "average_net_force_kn": round(CAR_MASS_KG * deceleration / 1000, 1),
                    "kinetic_energy_loss_mj": round(energy_loss_mj, 2),
                }
            )
        index += 1
    return events


def write_csv(events):
    with (RESULTS_FOLDER / "sainz_braking_summary.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=events[0].keys())
        writer.writeheader()
        writer.writerows(events)


def plot_sainz_events(samples, events):
    """Make an overview trace plus event-level energy and distance plots."""
    times = [sample["time_s"] for sample in samples]
    speeds = [sample["speed"] for sample in samples]
    brake_states = [sample["brake"] / 100 for sample in samples]

    figure, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True, height_ratios=[3, 1])
    axes[0].plot(times, speeds, color="crimson", linewidth=2)
    axes[0].set(title="Carlos Sainz: 2023 Monza Q3 Fastest Lap", ylabel="Speed (km/h)")
    axes[0].grid(alpha=0.3)
    axes[1].step(times, brake_states, where="post", color="black")
    axes[1].set(xlabel="Time from first telemetry sample (s)", ylabel="Brake state")
    axes[1].set_yticks([0, 1], ["off", "on"])
    axes[1].grid(alpha=0.3)
    figure.tight_layout()
    figure.savefig(RESULTS_FOLDER / "sainz_speed_and_brake.png", dpi=200)
    plt.close(figure)

    numbers = [event["event"] for event in events]
    energy = [event["kinetic_energy_loss_mj"] for event in events]
    distance = [event["braking_distance_m"] for event in events]
    figure, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    axes[0].bar(numbers, energy, color="crimson")
    axes[0].set(title="Kinetic-Energy Loss", xlabel="Braking event", ylabel="Energy loss (MJ)")
    axes[0].set_xticks(numbers)
    axes[0].grid(axis="y", alpha=0.3)
    axes[1].bar(numbers, distance, color="steelblue")
    axes[1].set(title="Numerically Integrated Braking Distance", xlabel="Braking event", ylabel="Distance (m)")
    axes[1].set_xticks(numbers)
    axes[1].grid(axis="y", alpha=0.3)
    figure.tight_layout()
    figure.savefig(RESULTS_FOLDER / "sainz_energy_and_braking_distance.png", dpi=200)
    plt.close(figure)


def plot_driver_comparison(sainz, verstappen):
    """Compare speed traces using lap percentage to align different lap lengths."""
    figure, axis = plt.subplots(figsize=(10, 5))
    for samples, driver, color in ((sainz, "Carlos Sainz", "crimson"), (verstappen, "Max Verstappen", "royalblue")):
        final_time = samples[-1]["time_s"]
        lap_percent = [100 * sample["time_s"] / final_time for sample in samples]
        axis.plot(lap_percent, [sample["speed"] for sample in samples], label=driver, color=color, linewidth=2)
    axis.set(title="Speed Comparison: Fastest 2023 Monza Q3 Laps", xlabel="Lap completion (%)", ylabel="Speed (km/h)")
    axis.grid(alpha=0.3)
    axis.legend()
    figure.tight_layout()
    figure.savefig(RESULTS_FOLDER / "sainz_vs_verstappen_speed.png", dpi=200)
    plt.close(figure)

    # Interpolate both traces onto the same normalized-lap grid. This exposes
    # small differences that are hard to see when the two speed lines overlap.
    def speed_at_lap_percent(samples, percent):
        final_time = samples[-1]["time_s"]
        positions = [100 * sample["time_s"] / final_time for sample in samples]
        speeds = [sample["speed"] for sample in samples]
        right = bisect_left(positions, percent)
        if right == 0:
            return speeds[0]
        if right == len(positions):
            return speeds[-1]
        left = right - 1
        fraction = (percent - positions[left]) / (positions[right] - positions[left])
        return speeds[left] + fraction * (speeds[right] - speeds[left])

    grid = [index * 0.5 for index in range(201)]
    speed_difference = [speed_at_lap_percent(sainz, point) - speed_at_lap_percent(verstappen, point) for point in grid]
    figure, axis = plt.subplots(figsize=(10, 4.5))
    axis.axhline(0, color="black", linewidth=0.8)
    axis.plot(grid, speed_difference, color="purple", linewidth=1.7)
    axis.fill_between(grid, speed_difference, 0, where=[value >= 0 for value in speed_difference], color="crimson", alpha=0.3, label="Sainz faster")
    axis.fill_between(grid, speed_difference, 0, where=[value < 0 for value in speed_difference], color="royalblue", alpha=0.3, label="Verstappen faster")
    axis.set(title="Speed Difference: Sainz Minus Verstappen", xlabel="Lap completion (%)", ylabel="Speed difference (km/h)")
    axis.grid(alpha=0.3)
    axis.legend()
    figure.tight_layout()
    figure.savefig(RESULTS_FOLDER / "sainz_minus_verstappen_speed.png", dpi=200)
    plt.close(figure)


def plot_track_map(samples, location_path):
    """Plot the approximate circuit path colored by nearest speed sample."""
    with location_path.open(encoding="utf-8") as file:
        positions = json.load(file)
    for point in positions:
        point["timestamp"] = datetime.fromisoformat(point["date"])
    positions.sort(key=lambda point: point["timestamp"])

    car_times = [sample["timestamp"] for sample in samples]
    def closest_car_sample(timestamp):
        right = bisect_left(car_times, timestamp)
        if right == 0:
            return samples[0]
        if right == len(samples):
            return samples[-1]
        before, after = samples[right - 1], samples[right]
        if timestamp - before["timestamp"] <= after["timestamp"] - timestamp:
            return before
        return after

    matched = [closest_car_sample(point["timestamp"]) for point in positions]
    x = [point["x"] for point in positions]
    y = [point["y"] for point in positions]
    speeds = [sample["speed"] for sample in matched]
    figure, (speed_axis, brake_axis) = plt.subplots(1, 2, figsize=(13, 6))

    speed_axis.plot(x, y, color="lightgray", linewidth=2, zorder=1)
    scatter = speed_axis.scatter(x, y, c=speeds, cmap="turbo", s=18, zorder=2)
    colorbar = figure.colorbar(scatter, ax=speed_axis)
    colorbar.set_label("Nearest recorded speed (km/h)")
    speed_axis.set(title="Speed Map", xlabel="Approximate X position", ylabel="Approximate Y position")
    speed_axis.set_aspect("equal", adjustable="box")

    brake_axis.plot(x, y, color="forestgreen", linewidth=3, zorder=1)
    for index in range(len(x) - 1):
        brake_on = matched[index]["brake"] == 100
        brake_axis.plot(
            x[index : index + 2],
            y[index : index + 2],
            color="crimson" if brake_on else "forestgreen",
            linewidth=3,
            zorder=2,
        )
    brake_axis.set(title="Brake-State Map", xlabel="Approximate X position", ylabel="Approximate Y position")
    brake_axis.set_aspect("equal", adjustable="box")
    brake_axis.legend(
        handles=[
            Line2D([0], [0], color="crimson", linewidth=3, label="Brake on"),
            Line2D([0], [0], color="forestgreen", linewidth=3, label="Brake off"),
        ],
        loc="best",
    )
    figure.suptitle("Carlos Sainz: 2023 Monza Q3 Fastest Lap", fontsize=16)
    figure.tight_layout()
    figure.savefig(RESULTS_FOLDER / "sainz_monza_speed_braking_map.png", dpi=200)
    plt.close(figure)


def main():
    RESULTS_FOLDER.mkdir(exist_ok=True)
    sainz = load_lap(SAINZ_FILE)
    events = braking_events(sainz)
    write_csv(events)
    plot_sainz_events(sainz, events)

    print("Carlos Sainz braking-event results")
    for event in events:
        print(
            f"Event {event['event']}: {event['braking_distance_m']} m, "
            f"{event['average_net_force_kn']} kN net force, "
            f"{event['kinetic_energy_loss_mj']} MJ energy loss"
        )

    if VERSTAPPEN_FILE.exists():
        verstappen = load_lap(VERSTAPPEN_FILE)
        plot_driver_comparison(sainz, verstappen)
        print("Created Sainz-versus-Verstappen speed comparison plot.")
    else:
        print("Run py download_verstappen_data.py to add the driver comparison plot.")

    if LOCATION_FILE.exists():
        plot_track_map(sainz, LOCATION_FILE)
        print("Created Monza speed and braking map.")
    else:
        print("Run py download_sainz_location.py to add the Monza track map.")


if __name__ == "__main__":
    main()
