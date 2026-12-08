"""Analyze braking events in Carlos Sainz's 2023 Monza qualifying telemetry.

Run from this project folder with:
    py run_analysis.py
"""

import csv
import json
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt


DATA_FILE = Path("data/sainz_monza_2023_q3_fastest_lap.json")
RESULTS_FOLDER = Path("results")
CAR_MASS_KG = 798.0  # Assumed 2023 minimum car-plus-driver mass, excluding fuel.
G = 9.80665


def load_samples():
    """Read the saved OpenF1 telemetry and measure time from the first sample."""
    with DATA_FILE.open(encoding="utf-8") as file:
        samples = json.load(file)

    for sample in samples:
        sample["time"] = datetime.fromisoformat(sample["date"])
    samples.sort(key=lambda sample: sample["time"])

    first_time = samples[0]["time"]
    for sample in samples:
        sample["time_s"] = (sample["time"] - first_time).total_seconds()
    return samples


def find_braking_events(samples):
    """Return summary data for each contiguous brake-on interval."""
    events = []
    index = 0

    while index < len(samples):
        if samples[index]["brake"] != 100:
            index += 1
            continue

        start_index = index
        while index + 1 < len(samples) and samples[index + 1]["brake"] == 100:
            index += 1
        end_index = index

        start = samples[start_index]
        end = samples[end_index]
        duration_s = end["time_s"] - start["time_s"]

        # Ignore one-sample events because no interval duration can be measured.
        if duration_s > 0:
            start_speed_m_s = start["speed"] / 3.6
            end_speed_m_s = end["speed"] / 3.6
            deceleration_m_s2 = (start_speed_m_s - end_speed_m_s) / duration_s
            kinetic_energy_loss_mj = (
                0.5 * CAR_MASS_KG * (start_speed_m_s**2 - end_speed_m_s**2) / 1_000_000
            )

            events.append(
                {
                    "event": len(events) + 1,
                    "start_time_s": round(start["time_s"], 2),
                    "duration_s": round(duration_s, 2),
                    "speed_start_kmh": start["speed"],
                    "speed_end_kmh": end["speed"],
                    "average_deceleration_m_s2": round(deceleration_m_s2, 2),
                    "average_deceleration_g": round(deceleration_m_s2 / G, 2),
                    "kinetic_energy_loss_mj": round(kinetic_energy_loss_mj, 2),
                }
            )

        index += 1

    return events


def save_summary(events):
    """Save the calculated values as a CSV file."""
    with (RESULTS_FOLDER / "braking_summary.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=events[0].keys())
        writer.writeheader()
        writer.writerows(events)


def make_plots(samples, events):
    """Create a full-lap telemetry plot and a deceleration comparison plot."""
    time_s = [sample["time_s"] for sample in samples]
    speed = [sample["speed"] for sample in samples]
    brake = [sample["brake"] / 100 for sample in samples]

    figure, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True, height_ratios=[3, 1])
    axes[0].plot(time_s, speed, color="crimson", linewidth=2)
    axes[0].set(title="Carlos Sainz: 2023 Monza Q3 Fastest Lap", ylabel="Speed (km/h)")
    axes[0].grid(alpha=0.3)
    axes[1].step(time_s, brake, where="post", color="black")
    axes[1].set(xlabel="Time from first telemetry sample (s)", ylabel="Brake state")
    axes[1].set_yticks([0, 1], ["off", "on"])
    axes[1].grid(alpha=0.3)
    figure.tight_layout()
    figure.savefig(RESULTS_FOLDER / "lap_speed_and_brake.png", dpi=200)
    plt.close(figure)

    event_numbers = [event["event"] for event in events]
    decelerations = [event["average_deceleration_g"] for event in events]
    figure, axis = plt.subplots(figsize=(8, 4.5))
    axis.bar(event_numbers, decelerations, color="crimson")
    axis.set(
        title="Average Deceleration During Brake-On Intervals",
        xlabel="Braking event",
        ylabel="Average deceleration (g)",
    )
    axis.set_xticks(event_numbers)
    axis.grid(axis="y", alpha=0.3)
    figure.tight_layout()
    figure.savefig(RESULTS_FOLDER / "braking_deceleration.png", dpi=200)
    plt.close(figure)


def main():
    RESULTS_FOLDER.mkdir(exist_ok=True)
    samples = load_samples()
    events = find_braking_events(samples)
    save_summary(events)
    make_plots(samples, events)

    print(f"Analyzed {len(samples)} telemetry samples.")
    for event in events:
        print(
            f"Event {event['event']}: {event['speed_start_kmh']} to "
            f"{event['speed_end_kmh']} km/h, {event['average_deceleration_g']} g average deceleration"
        )


if __name__ == "__main__":
    main()
