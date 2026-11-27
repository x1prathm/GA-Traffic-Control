# GA-Traffic-Control

This project studies whether a Genetic Algorithm can tune an adaptive traffic
signal policy for a simulated four-way intersection.

The base version models one straight-through lane per approach. North and South
share one green phase, and East and West share the other. Yellow and all-red
intervals separate the green phases. Vehicles wait in queues and are released
along their straight-through route when their approach has green.

Traffic inputs are synthetic. A seeded generator writes arrival times and
approaches to CSV files. Reusing a trace lets controllers face the same traffic
during a comparison.

## Run the hand-written example

From the project root, run:

```sh
python3 simulation/read_arrivals.py
python3 simulation/intersection.py
```

The first command shows how the CSV rows are assigned to approach queues. The
second command replays the sample for 24 seconds with four-second green phases.
Each green phase is followed by one yellow second and one all-red second.
Vehicles are enqueued before that second's green service. At most one vehicle
from each green approach is released per second.

The program reports arrivals, vehicles served, vehicles remaining, total and
average waiting time, and peak queue size. Waiting time is measured from
arrival until release through the intersection.

## Generate repeatable traffic

The generator supports balanced traffic, heavier North-South traffic, and an
East-West burst. For example:

```sh
python3 -m simulation.arrivals balanced --seconds 300 --seed 5100 > data/balanced.csv
python3 -m simulation.intersection data/balanced.csv --seconds 300
```

Change the scenario to `north-south-heavy` or `east-west-burst` to create
other arrival patterns. The same scenario, duration, and seed produce the same
trace. Use identical traces and run durations when comparing controllers.

The arrival rates and signal timings are experimental settings for this
classroom simulation. They do not represent measured real-world traffic.

## Current code

- `data/example_arrivals.csv` is the small hand-written trace.
- `simulation/read_arrivals.py` reads the trace and displays the queues.
- `simulation/arrivals.py` generates seeded synthetic traffic CSV data.
- `simulation/intersection.py` runs the fixed-time baseline and reports metrics.

## Project sequence

1. Validate the input trace and fixed-time baseline.
2. Add a simple adaptive controller that uses current queue lengths and waits.
3. Implement the Genetic Algorithm operators and train policy parameters
   against simulated traffic.
4. Compare fixed-time, hand-tuned adaptive, and GA-tuned adaptive controllers
   on the same held-out traces.
5. Document results, limits, reproduction instructions, and actual individual
   contributions in the repository and final project summary.

The GitHub Project board should track each milestone with an owner and status.
Pull requests should explain the change and how to run it.
