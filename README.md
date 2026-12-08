# F1 Braking Analysis: 2023 Monza Qualifying

This project analyzes braking events from Carlos Sainz's fastest lap in the 2023 Italian Grand Prix qualifying session at Monza. It uses time-stamped public telemetry to identify when the brakes were applied, calculate observed speed changes and average deceleration, and estimate the change in the car's kinetic energy.

## Research question

How do speed, average deceleration, and kinetic-energy change vary across braking events during one Formula 1 qualifying lap?

## Data

The saved dataset contains 295 samples from Carlos Sainz's lap 19, his 80.294 s pole-position lap. It was retrieved from the [OpenF1 public API](https://openf1.org/docs/).

Available fields include time, speed, brake state, throttle, gear, RPM, and DRS. `brake` is a binary state: `100` means the brake pedal is reported as applied and `0` means it is not. The data does not provide brake pressure, brake temperature, or direct brake force.

## Method

The analysis script finds each contiguous run of brake-on telemetry samples. For each interval with nonzero duration, it calculates:

- starting, ending, and minimum speed;
- interval duration;
- average deceleration, from the observed change in speed divided by observed duration; and
- kinetic-energy change, using `E = 1/2 m v^2` and an assumed 798 kg car-plus-driver mass.

The kinetic-energy calculation represents energy removed from the car, not heat absorbed entirely by the brakes. Aerodynamic drag, rolling resistance, and engine braking also contribute.

## Run the analysis

1. Install Python 3 and Matplotlib:

   ```powershell
   python -m pip install matplotlib
   ```

2. Run the script from this folder:

   ```powershell
   py run_analysis.py
   ```

The script writes these generated files to `results/`:

- `braking_event_summary.csv`
- `lap_speed_and_brake_state.png`
- `braking_event_deceleration.png`

## Limits

The OpenF1 data is sampled at roughly 3.7 Hz. The calculated values are therefore interval averages, not high-resolution measurements. The data describes a real lap, while the kinetic-energy calculation depends on a stated mass assumption.
