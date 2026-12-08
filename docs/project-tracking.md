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
| Genetic Algorithm | Retrained with normalized weights | Seven of eight search seeds selected queue **1.00**, wait **0.00**; weights sum to one. |
| Held-out comparison | Complete for current model | Five new seeds per scenario were compared across all three controllers using shared traces. |
| Project scope | Defined | Crosswalks are static markings only. Active pedestrian behavior and emergency-vehicle priority are out of scope. |
| Safety fallback | Not implemented | A signal fallback mode remains a possible future improvement. |
| Project tracking | In progress | This file records the current experiment and the next evaluation step. |

## Experiment setup

- Run length: 300 simulated seconds per trace.
- Training: 12 synthetic traces (four scenarios, three seeds per scenario).
- Current two-lane GA result: queue weight **1.00**, wait weight **0.00**; the GA searches relative priorities that sum to one.
- Training average served wait for search seed **5100**: **2.64 seconds**; **21 cars remained of 2,323 arrivals** across the training traces.
- Default adaptive weights: queue weight **2.00**, wait weight **1.50**.
- Held-out test seeds: **6200**, **6201**, **6202**, and **6203** for rush-hour, balanced, north-south-heavy, and east-west-burst respectively.
- Each controller was run against the same CSV within a scenario, making the comparison within each row repeatable and fair.
- Two-lane evaluation: 20 traces, 300 simulated seconds each, with held-out seeds **6300–6304** in every scenario.

## GA search-seed results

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

## Two-lane held-out results

These results use five new seeds per scenario. Each controller received the
same generated traces. Average peak queue is averaged over the five traces;
fitness uses pooled waiting time and remaining vehicles.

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
2. Add a maximum green time and a rule to prevent one direction from waiting indefinitely.
3. Let the GA tune signal timings as well as queue and wait priorities.
4. Improve vehicle spacing and movement through the intersection.
5. Compare alternative fitness penalties for cars left waiting and evaluate denser traffic over longer runs.
6. Update this tracking sheet after each milestone with the date, work completed, evidence, and next action.

## Minimum-green timing gene (December 2026)

A GA candidate is now `(queue_weight, wait_weight, min_green)`, where `min_green` is an integer from 4 to 12 seconds. It is passed to `simulate(green_seconds=...)`. The baseline candidate keeps the default 4 s, fixed-time control is unchanged, and the 15-second maximum-green cap and yellow/all-red transitions are intact.

Result: GA searches with seeds 5100, 5200, 5400 and 5500 chose queue 1.00 / wait 0.00 / min green 4 s; seed 5300 chose queue 0.57 / wait 0.43 / min green 4 s. Under the current fitness, the lowest allowed value was always selected, so timing optimization did not improve on the 4 s baseline. A forced 8 s minimum green was worse (overall fitness 3.900 vs 2.642 on 20 traces of 600 s, seeds 6300-6304).
