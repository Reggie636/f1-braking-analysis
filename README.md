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
   py extended_analysis.py
   ```

The script writes these generated files to `results/`:

- `braking_event_summary.csv`
- `lap_speed_and_brake_state.png`
- `braking_event_deceleration.png`

## Limits

The OpenF1 data is sampled at roughly 3.7 Hz. The calculated values are therefore interval averages, not high-resolution measurements. The data describes a real lap, while the kinetic-energy calculation depends on a stated mass assumption.

## Results and interpretation

The speed trace shows repeated acceleration on Monza's long straights followed by short, intense braking intervals. The first braking event is the largest observed speed reduction: the car slows from 344 km/h to 87 km/h in 2.76 s. Its average deceleration is 2.64 g, and the model estimates that the car loses about 3.41 MJ of kinetic energy during that interval.

Three other major events also have average decelerations above 2 g: event 3 (289 to 117 km/h, 2.44 g), event 5 (266 to 196 km/h, 2.61 g), and event 6 (286 to 202 km/h, 2.38 g). Event 2 is much smaller at 0.39 g and is likely a brief braking adjustment rather than a major braking zone.

These values describe the car's observed deceleration. They should not be interpreted as direct measurements of brake force or brake temperature. The lost kinetic energy is removed by a combination of braking, aerodynamic drag, rolling resistance, and engine braking.

## Extended analysis and driver comparison

`extended_analysis.py` uses trapezoidal numerical integration of the speed data to estimate braking distance. It also estimates the average net longitudinal force with `F = ma` and the kinetic-energy loss during each braking interval.

To download Max Verstappen's fastest lap from the same qualifying session and make a speed comparison plot, run:

```powershell
py download_verstappen_data.py
py extended_analysis.py
```

The comparison aligns each driver's telemetry by percentage of the lap completed, allowing two laps with slightly different durations to be displayed on one graph.

The analysis also produces a speed-difference plot, defined as Sainz speed minus Verstappen speed at the same normalized lap percentage. Positive values show where Sainz is faster; negative values show where Verstappen is faster.

## Track-map visualization

To create a Monza map colored by the nearest recorded speed, run:

```powershell
py download_sainz_location.py
py extended_analysis.py
```

The figure uses separate maps so speed and braking remain easy to read: the left map colors the circuit by speed, while the right map shows brake-on segments in red and brake-off segments in green. The position coordinates are approximate and are used to show progression around the circuit, not an exact racing line.

## Animated two-driver replay

To create a telemetry-driven GIF replay of both fastest laps, first download Verstappen's position data and install Pillow, then run the animation script:

```powershell
py download_verstappen_location.py
py -m pip install pillow
py animate_lap_replay.py
```

The replay aligns each driver's recorded lap by percentage complete. It is a visual comparison of two separate qualifying laps, not a wheel-to-wheel recreation of both cars on track at the same time.
