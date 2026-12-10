# Project Tracking and Evaluation Summary

## Project

**GA-Traffic-Control** is a Python simulation of a four-approach intersection. It compares a fixed-time signal plan with an adaptive policy whose queue and waiting-time weights are tuned by a Genetic Algorithm (GA).

## Current status

| Work area | Status | Notes |
| --- | --- | --- |
| Traffic-arrival input | Complete | CSV input and seeded synthetic arrival generation are available. |
| Fixed-time controller | Complete | Baseline uses a fixed North-South / East-West cycle. |
| Adaptive controller | Complete | Chooses between the two signal phases using queue and wait scores. |
| Two-lane approaches | Implemented and reevaluated | Cars queue in separate parallel lanes on each approach; the controller can serve up to two cars per green second. |
| Pedestrian crossings | Marked only | Painted crossing strips are shown; pedestrians and pedestrian signals are not simulated. |
| Genetic Algorithm | Evaluated with a timing gene | Candidates include queue and wait weights that sum to one, plus a 4–12 second minimum green. Current searches select the 4-second lower bound. |
| Held-out comparison | Complete for current model | Five shared seeds per scenario were compared across four controller configurations, including an 8-second minimum-green sensitivity case. |
| Project scope | Defined | Crosswalks are static markings only. Active pedestrian behavior and emergency-vehicle priority are out of scope. |
| Safety fallback | Not implemented | A signal fallback mode remains a possible future improvement. |
| Signal fairness checks | Complete | Regression checks cover minimum green, the 15-second opposing-phase cap, empty opposing queues, and yellow/all-red transitions. |
| Wait-time fairness | Implemented and compared | Oldest wait adds a small scaled bonus; GA fitness penalizes long waits and queue length remains the stronger weighted signal. |
| Project tracking | Current | Results, limitations, and remaining project refinements are recorded below. |

## Experiment setup

- Run length: 300 simulated seconds per trace.
- Training: 12 synthetic traces (four scenarios, three seeds per scenario).
- Current two-lane GA result: queue weight **0.70**, wait weight **0.30**, minimum green **4 seconds**; queue weight is constrained to stay at least 0.70.
- Training average served wait for search seed **5100**: **2.78 seconds**; **26 cars remained of 2,323 arrivals** across the training traces. Average per-run longest wait was **8.25 seconds**.
- Default adaptive weights: queue weight **2.00**, wait weight **1.50**.
- Held-out test seeds: **6200**, **6201**, **6202**, and **6203** for rush-hour, balanced, north-south-heavy, and east-west-burst respectively.
- Each controller was run against the same CSV within a scenario, making the comparison within each row repeatable and fair.
- Two-lane evaluation: 20 traces, 300 simulated seconds each, with held-out seeds **6300–6304** in every scenario.

## Earlier GA search-seed results

These searches predate the wait-age scaling and longest-wait fitness term
described later in this document.

Each search used its own 12 generated training traces. Fitness values are
comparable within each row, not across different search seeds.

| Search seed | Baseline fitness | Selected weights (queue, wait) | GA fitness |
| ---: | ---: | ---: | ---: |
| 5100 | 2.861 | 1.00, 0.00 | 2.702 |
| 5200 | 2.828 | 1.00, 0.00 | 2.587 |
| 5300 | 2.740 | 0.57, 0.43 | 2.740 |
| 5400 | 2.823 | 1.00, 0.00 | 2.563 |
| 5500 | 2.873 | 1.00, 0.00 | 2.673 |
| 5600 | 2.753 | 1.00, 0.00 | 2.622 |
| 5700 | 2.838 | 1.00, 0.00 | 2.651 |
| 5800 | 2.907 | 1.00, 0.00 | 2.632 |

## Previous one-lane held-out results

These results are retained as a record of the earlier one-lane model. They do
not evaluate the current two-lane service capacity.

| Scenario | Controller | Arrived | Served | Remaining | Total wait (s) | Avg. served wait (s) | Peak queue |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Rush-hour | Fixed-time | 166 | 164 | 2 | 667 | 4.1 | 8 |
| Rush-hour | Default adaptive | 166 | 165 | 1 | 595 | 3.6 | 6 |
| Rush-hour | GA weights | 166 | 165 | 1 | 595 | 3.6 | 6 |
| Balanced | Fixed-time | 139 | 136 | 3 | 501 | 3.7 | 6 |
| Balanced | Default adaptive | 139 | 137 | 2 | 383 | 2.8 | 6 |
| Balanced | GA weights | 139 | 137 | 2 | 356 | 2.6 | 5 |
| North-South-heavy | Fixed-time | 240 | 229 | 11 | 2863 | 12.5 | 19 |
| North-South-heavy | Default adaptive | 240 | 240 | 0 | 994 | 4.1 | 10 |
| North-South-heavy | GA weights | 240 | 239 | 1 | 795 | 3.3 | 9 |
| East-West-burst | Fixed-time | 233 | 230 | 3 | 3287 | 14.3 | 33 |
| East-West-burst | Default adaptive | 233 | 231 | 2 | 1028 | 4.5 | 13 |
| East-West-burst | GA weights | 233 | 230 | 3 | 988 | 4.3 | 14 |

## Two-lane held-out results before wait-fairness update

These results use five new seeds per scenario, before the wait-fairness update.
Each controller received the same generated traces. Average peak queue is
averaged over the five traces; the earlier fitness used pooled waiting time
and remaining vehicles without a longest-wait term.

| Scenario | Controller | Arrived | Served | Remaining | Avg. served wait (s) | Avg. peak queue | Fitness |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Balanced | Fixed-time | 744 | 733 | 11 | 3.14 | 6.40 | 3.246 |
| Balanced | Default adaptive | 744 | 742 | 2 | 2.78 | 6.80 | 2.796 |
| Balanced | GA adaptive | 744 | 742 | 2 | 2.53 | 6.40 | 2.548 |
| North-South-heavy | Fixed-time | 1,196 | 1,171 | 25 | 3.30 | 9.20 | 3.440 |
| North-South-heavy | Default adaptive | 1,196 | 1,186 | 10 | 2.77 | 8.40 | 2.830 |
| North-South-heavy | GA adaptive | 1,196 | 1,185 | 11 | 2.48 | 8.40 | 2.552 |
| East-West-burst | Fixed-time | 1,095 | 1,084 | 11 | 3.32 | 10.40 | 3.392 |
| East-West-burst | Default adaptive | 1,095 | 1,093 | 2 | 3.03 | 10.80 | 3.046 |
| East-West-burst | GA adaptive | 1,095 | 1,093 | 2 | 2.73 | 10.20 | 2.742 |
| Rush-hour | Fixed-time | 904 | 892 | 12 | 3.23 | 8.80 | 3.323 |
| Rush-hour | Default adaptive | 904 | 901 | 3 | 2.87 | 9.20 | 2.889 |
| Rush-hour | GA adaptive | 904 | 899 | 5 | 2.64 | 8.40 | 2.681 |
| Overall | Fixed-time | 3,939 | 3,880 | 59 | 3.26 | 8.70 | 3.363 |
| Overall | Default adaptive | 3,939 | 3,922 | 17 | 2.87 | 8.80 | 2.897 |
| Overall | GA adaptive | 3,939 | 3,919 | 20 | 2.60 | 8.35 | 2.634 |

The normalized **1.00/0.00** candidate produced the same held-out metrics as
the earlier **7.92/0.00** queue-only candidate. Seven of eight GA search seeds
selected queue-only control; the remaining seed retained the baseline weights.

## Interpretation

On the two-lane held-out comparison, GA weights had lower pooled fitness than default adaptive control in every scenario. Overall, GA weights lowered average served wait from 2.87 to 2.60 seconds and average peak queue from 8.80 to 8.35 cars. It left 20 cars waiting, compared with 17 for default adaptive control. These results favor the GA under the current fitness score, but are limited to five synthetic seeds per scenario.

Using the GA's current fitness definition—`(total waiting seconds + 10 × cars remaining) / cars arrived`—the pooled score over the previous one-lane traces was approximately **9.65** for fixed-time, **3.92** for default adaptive, and **3.60** for GA weights. On the current two-lane traces, the corresponding scores are **3.363**, **2.897**, and **2.634**. These synthetic results do not establish that the GA will always perform better.

## Data and limitations

The arrival traces in this experiment are generated by the project's own seeded demand model. They are synthetic inputs, not traffic counts collected from a real intersection or an external traffic-data source. The current model represents two straight-through lanes for each of four approaches and two conflicting signal phases. Pedestrians, turning traffic, emergency vehicles, sensor noise, and real-world signal timing rules are outside this evaluation.

## Next steps

1. Refine the GUI layout, controls, and vehicle display.
2. Improve vehicle spacing and movement through the intersection.
3. Compare alternative fitness penalties for cars left waiting and evaluate denser traffic over longer runs.

These are future refinements. The assigned minimum-green timing work, repeatable
controller comparison, and fairness regression checks are complete for the
current model.

## Fairness regression checks and handoff

Run the focused checks from the repository root:

```sh
python3 -m unittest discover -s tests -v
```

The checks confirm that the adaptive controller:

- Holds its current phase through the configured minimum green.
- Yields to a waiting opposing phase when the maximum-green cap is reached,
  even if the current phase has much heavier demand.
- Does not switch phases solely because the maximum duration elapsed when the
  opposing phase has no waiting vehicles.
- Waits for both yellow and all-red intervals before serving the opposing
  phase.

The current default maximum-green cap is 15 seconds. These checks verify the
simulator's controller behavior; they do not establish timing compliance for a
real intersection. The timing gene, comparative results, and sensitivity
experiment are documented in the sections below. No pedestrian behavior or
emergency-vehicle priority is included in scope.

## Wait-time fairness update (December 2026)

The adaptive controller now adds the oldest vehicle's wait divided by ten to
the phase score before applying the wait weight. At the GA's fairness weights
(0.70 queue, 0.30 wait), the wait bonus can help break close choices while
queue length remains the stronger weighted input. The GA is restricted to queue
weights of at least 0.70 and its fitness now includes 0.25 times each run's
longest wait, averaged across training traces. Longest wait includes vehicles
still queued when a run ends. The GUI shows the longest current wait during a
run.

The updated GA search (seed 5100, 20 candidates, 20 generations, 12 training
traces) retained the baseline fairness weights of **0.70 queue, 0.30 wait**
and a **4-second minimum green**. On the same 20 held-out traces used for the
prior two-lane comparison (300 seconds each, seeds 6300–6304 per scenario),
queue-only weights had an average served wait of **2.61 s**, average longest
wait of **9.25 s**, and **20** vehicles left at the end. Fairness weights had
an average served wait of **2.85 s**, average longest wait of **8.25 s**, and
**17** vehicles left. The revised fitness was **4.959** for queue-only and
**4.946** for fairness weights. This is a modest fairness tradeoff: the longest
wait improved by one second and three fewer vehicles remained, while average
served wait increased by about 0.24 seconds. It is still a synthetic
simulation result and does not predict real-world signal performance.


## Controller comparison
The four controllers were evaluated using the same generated traffic traces to provide a controlled comparison.

### Experiment setup

- Four traffic scenarios: balanced, north-south-heavy, east-west-burst, and rush-hour.
- Five random seeds per scenario (6300-6304).
- 300 simulated seconds per trace.
- 20 total evaluation traces.
- Controllers: fixed-time, default adaptive, GA adaptive, and GA adaptive with an 8-second minimum green duration.
- Lower fitness indicates better performance.

### Overall results

| Controller | Arrived | Served | Remaining | Avg. wait (s) | Avg. peak queue | Fitness |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed-time | 3,939 | 3,880 | 59 | 3.26 | 8.70 | 3.363 |
| Default adaptive | 3,939 | 3,922 | 17 | 2.89 | 8.90 | 2.921 |
| GA adaptive | 3,939 | 3,919 | 20 | 2.61 | 8.35 | 2.647 |
| GA, 8 s minimum green | 3,939 | 3,880 | 59 | 3.91 | 11.20 | 4.006 |

### Findings

The GA adaptive controller achieved the lowest overall fitness (2.647) and average waiting time (2.61 seconds). Compared with fixed-time control, its fitness was approximately 21.3% lower.

The default adaptive controller served three more vehicles than the GA adaptive controller and left three fewer vehicles unserved. Therefore, the GA controller achieved the best fitness and average waiting time, but did not lead every individual metric.

The 8-second minimum-green configuration performed worse than the GA-selected 4-second configuration in this evaluation.

These results apply to the project's synthetic traffic scenarios and current simulation settings; they do not establish real-world traffic performance.
## Minimum-green timing gene (December 2026)

The Genetic Algorithm (GA) now optimizes three parameters: queue weight, waiting-time weight, and minimum green duration. A candidate is represented as `(queue_weight, wait_weight, min_green)`, where the minimum green duration is an integer between 4 and 12 seconds.

The minimum green duration is passed to the adaptive controller through `simulate(green_seconds=...)`. The baseline uses 4 seconds. The maximum-green fairness cap remains 15 seconds, and yellow/all-red transitions are preserved.

### Earlier minimum-green sensitivity experiment

This experiment used the pre-fairness queue-only GA weights and fitness score.

A controlled sensitivity experiment evaluated nine minimum-green settings using:

- Four synthetic traffic scenarios.
- Ten random seeds (6300–6309).
- 300 simulated seconds per trace.
- GA-selected queue and wait weights of **1.00 and 0.00**.
- Identical generated traffic traces for every timing setting.

The experiment aggregated results across all 40 traces.

| Minimum green (s) | Arrived | Served | Remaining | Avg. served wait (s) | Fitness |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 7,718 | 7,664 | 54 | 2.59 | **2.645** |
| 5 | 7,718 | 7,632 | 86 | 2.91 | 2.986 |
| 6 | 7,718 | 7,636 | 82 | 3.34 | 3.409 |
| 7 | 7,718 | 7,631 | 87 | 3.54 | 3.615 |
| 8 | 7,718 | 7,609 | 109 | 3.85 | 3.942 |
| 9 | 7,718 | 7,633 | 85 | 4.10 | 4.168 |
| 10 | 7,718 | 7,597 | 121 | 4.40 | 4.488 |
| 11 | 7,718 | 7,590 | 128 | 4.73 | 4.820 |
| 12 | 7,718 | 7,639 | 79 | 4.96 | 5.012 |

### Interpretation

The 4-second minimum green setting achieved the lowest aggregate fitness (**2.645**) and served 7,664 vehicles, leaving 54 unserved at the end of the simulations.

The 12-second setting achieved the highest fitness (**5.012**). The 4-second setting therefore produced approximately 47.2% lower fitness than the 12-second setting under the current fitness function.

These findings support the GA's repeated selection of the 4-second lower bound. Under the current synthetic traffic scenarios, simulation duration, controller weights, and fitness function, shorter minimum green durations performed better overall.

This experiment is a sensitivity analysis of minimum green duration, not proof that four seconds is universally optimal for real-world intersections. The results are limited to the project's current simulation assumptions and synthetic traffic model.
