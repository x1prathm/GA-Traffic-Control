# GA-Traffic-Control

This project studies whether a Genetic Algorithm can tune an adaptive traffic
signal policy for a simulated four-way intersection.

The intersection models two straight-through lanes for each incoming approach.
North and South share one green phase, and East and West share the other. Yellow
and all-red intervals separate the green phases. Each green approach can serve
up to two queued vehicles per simulated second.

Painted pedestrian crossing strips are shown on all four sides. Pedestrian
arrivals, signals, and walking motion are not part of the simulation.

Traffic inputs are synthetic. A seeded generator writes arrival times and
approaches to CSV files. Reusing a trace lets controllers face the same traffic
during a comparison.

## Run the hand-written example

From the project root, run:

```sh
python3 simulation/read_arrivals.py
python3 -m simulation.intersection
python3 -m simulation.intersection --adaptive
```

The first command shows how the CSV rows are assigned to approach queues. The
second command runs fixed-time control. The third runs adaptive control, which
uses current queue lengths with a smaller bonus for the oldest wait to request
a phase. Every ten seconds of oldest wait adds one vehicle-equivalent before
its wait weight is applied. Both modes use
four-second minimum green periods and pass through one yellow second and one
all-red second when switching phases. Vehicles are enqueued before that
second's green service. Each green approach can release up to one vehicle from
each of its two lanes per simulated second.

The program reports arrivals, vehicles served, vehicles remaining, total,
average, and longest waiting time, and peak queue size. Waiting time is
measured from arrival until release through the intersection; vehicles still
queued at the end count toward the longest-wait measurement.

## View the intersection

Open the intersection from the project root and enter starting vehicle counts
for North, South, East, and West. The run duration defaults to 120 seconds and
can be changed in the window. Start the run, then use each `+1` button to add
vehicles manually while it is running. The adaptive controller uses the
weights found by the Genetic Algorithm:

```sh
python3 -m visualization.intersection_view
```

To launch it with the VS Code Python shortcut, open
`visualization/intersection_view.py` in the editor and press `Ctrl+Cmd+5`.
That shortcut runs the currently open Python file. The terminal command above
works from the project root as well.

The window shows the two signal phases, vehicles waiting in two lanes on each
approach, and vehicles moving through their straight-through routes. Its
statistics show arrivals, vehicles served, queues, peak queue, and average
wait. The display refreshes about 30 times per second, and each simulated
second lasts one real second. Use Start to run the scenario and Reset to replay
it. For repeatable generated
arrivals, provide a scenario and seed instead of entering counts:

```sh
python3 -m visualization.intersection_view --seconds 120 --scenario north-south-heavy --seed 5100
```

To animate a CSV trace, pass its path before the options, for example:

```sh
python3 -m visualization.intersection_view data/example_arrivals.csv --seconds 24
```

## Compare controllers

Run the fixed-time, default adaptive, and GA-weighted adaptive controllers on
the same generated traces. The comparison also reports an 8-second minimum-
green sensitivity case:

```sh
python3 -m optimization.evaluate_controllers
```

By default, the comparison uses five seeds per scenario, 300 simulated seconds
per trace, and seeds 6300 through 6304. Use `--seeds`, `--first-seed`, or
`--seconds` to change the evaluation range.

Adaptive mode accepts queue and wait weights. The defaults are 2.0 and 1.5.
For example, run the adaptive controller with a stronger wait-time preference:

```sh
python3 -m simulation.intersection data/rush-hour.csv --seconds 300 --adaptive --queue-weight 2.0 --wait-weight 3.0
```

These weights affect only adaptive mode. The Genetic Algorithm will search
weight combinations and compare the resulting performance scores.

## Search for adaptive weights

Run the first Genetic Algorithm search from the project root:

```sh
python3 -m optimization.genetic_algorithm --seconds 300 --population 20 --generations 20 --seed 5100
```

Each candidate contains queue and wait weights that sum to 1, with queue weight
at least 0.70 so queue length stays the stronger signal, plus a minimum green
duration from 4 to 12 seconds. The search uses balanced,
North-South-heavy, East-West-burst, and rush-hour traffic, with three repeatable
seeds for each scenario. Candidates are ranked by total served waiting time
per arrival, a ten-point penalty for each remaining vehicle normalized by
arrivals, and a 0.25-weighted average of each run's longest wait. The hand-
written fairness weights (0.70 queue, 0.30 wait) and 4-second minimum green
are included in the starting population as the baseline candidate.

The training score is a search objective, not the final evaluation. Compare
the selected parameters against the fixed-time and hand-written adaptive
policies on separate seeds before drawing conclusions.

Run the signal fairness regression checks from the project root with:

```sh
python3 -m unittest discover -s tests -v
```

Run the minimum-green sensitivity experiment with:

```sh
python3 -m experiments.timing_experiment
```

To run it with the VS Code Python shortcut, open
`experiments/timing_experiment.py` and press `Ctrl+Cmd+5`. It also works when
run directly with `python3 experiments/timing_experiment.py` from the project
root.

## Compare leftover-vehicle penalties on denser traffic

Run the penalty and traffic-density experiment from the project root:

```sh
python3 -m experiments.penalty_density_experiment
```

It runs every controller from `optimization/evaluate_controllers.py` on the
same seeded traces at 1x, 2x, and 3x the normal arrival probabilities, for
300-second and 900-second runs (seeds 7000-7009 for each of the four
scenarios, so 40 traces per condition). Each controller's results are scored
with four penalties for vehicles still waiting when the run ends: none, a flat
10 seconds (the current GA fitness), a flat 30 seconds, and the time each
leftover vehicle had already waited. The output is a set of Markdown tables
and a trace-by-trace comparison, and the full run takes a few seconds. Use
`--seeds` to change how many seeds run per scenario; the same seeds are used
for every condition. Results and their limits are written up in
`docs/project-tracking.md`.

For this experiment, `generate_arrivals()` accepts a `density` multiplier. Its
default of 1.0 produces the original traces.

## Generate repeatable traffic

The generator supports balanced traffic, heavier North-South traffic, an
East-West burst, and a rush-hour pattern that builds from light traffic to a
mid-run peak before easing off. Generate and run both balanced and rush-hour
traces with the same duration and seed:

```sh
python3 -m simulation.arrivals balanced --seconds 300 --seed 5100 > data/balanced.csv
python3 -m simulation.intersection data/balanced.csv --seconds 300
python3 -m simulation.intersection data/balanced.csv --seconds 300 --adaptive
python3 -m simulation.arrivals rush-hour --seconds 300 --seed 5100 > data/rush-hour.csv
python3 -m simulation.intersection data/rush-hour.csv --seconds 300
python3 -m simulation.intersection data/rush-hour.csv --seconds 300 --adaptive
```

The rush-hour scenario uses a 0.08 arrival probability per approach per second
in the first third, then 0.28 for North and South and 0.16 for East and West
in the middle third. In the final third, the probabilities are 0.14 and 0.12.
Change the scenario to `north-south-heavy` or `east-west-burst` for other
patterns. The same scenario, duration, and seed produce the same trace. Use
identical traces and run durations when comparing controllers.

The arrival rates and signal timings are experimental settings for this
classroom simulation. They do not represent measured real-world traffic.

For the 300-second runs with seed 5100 and four-second greens, the observed
fixed-time baseline results were:

| Scenario | Arrived | Served | Remaining | Total wait | Average wait | Peak queue |
|---|---:|---:|---:|---:|---:|---:|
| Balanced | 134 | 130 | 4 | 368 seconds | 2.8 seconds | 5 cars |
| Rush hour | 161 | 156 | 5 | 453 seconds | 2.9 seconds | 7 cars |

These figures describe those specific generated traces. They are not a
comparison between controllers or a claim about real traffic.

## Current code

- `data/example_arrivals.csv` is the small hand-written trace.
- `simulation/read_arrivals.py` reads the trace and displays the queues.
- `simulation/arrivals.py` generates seeded synthetic traffic CSV data.
- `simulation/intersection.py` runs fixed-time or adaptive control and reports metrics.
- `controller/adaptive.py` scores phase demand using queue length and oldest wait.
- `optimization/genetic_algorithm.py` searches queue and wait weights plus
  minimum green duration over repeatable training traces.
- `experiments/timing_experiment.py` compares minimum green durations from 4
  through 12 seconds on shared synthetic traffic traces.
- `experiments/penalty_density_experiment.py` compares penalties for vehicles
  left waiting across denser traffic and longer runs.

## Project sequence

1. Validate the input trace and fixed-time baseline.
2. Compare the simple adaptive policy with fixed-time control.
3. Implement the Genetic Algorithm operators and train policy parameters
   against simulated traffic.
4. Compare fixed-time, hand-tuned adaptive, and GA-tuned adaptive controllers
   on the same held-out traces.
5. Document results, limits, reproduction instructions, and actual individual
   contributions in the repository and final project summary.

The GitHub Project board should track each milestone with an owner and status.
Pull requests should explain the change and how to run it.
