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

1. Refine the GUI layout, controls, and vehicle display. **Done (December
   2026):** Start and Reset stay visible in smaller windows, and the dashboard
   shows a compact live summary of the current phase, arrivals, vehicles
   served, queue counts, peak queue, and average wait.
2. Improve vehicle spacing and movement through the intersection. **Done
   (December 2026):** cars stay centred in their lanes, stop behind the zebra
   crossings, keep a gap while queued and moving, and no longer overlap each
   other or the traffic lights. Simulation results are unchanged.
3. Compare alternative fitness penalties for cars left waiting and evaluate
   denser traffic over longer runs. **Done (December 2026):** see the
   leftover-vehicle penalty experiment at the end of this document.

The assigned minimum-green timing work, repeatable controller comparison, and
fairness regression checks are complete for the current model. A possible
next step is to retrain the GA with the "wait so far" penalty and denser
training traffic, then compare it on held-out seeds.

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
still queued when a run ends. The GUI keeps a compact live summary of arrivals,
service, queue counts, peak queue, and average wait.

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

## Leftover-vehicle penalty and denser-traffic experiment (December 2026)

This experiment checks two things: whether the choice of penalty for vehicles
still waiting at the end of a run changes which controller looks best, and
how the controllers hold up with denser traffic and longer runs.

Run it from the project root (it takes a few seconds):

```sh
python3 -m experiments.penalty_density_experiment
```

### Setup

- Controllers: the five from `optimization/evaluate_controllers.py`:
  fixed-time, default adaptive (0.57 queue / 0.43 wait), GA queue-only
  (1.00 / 0.00), GA fair weights (0.70 / 0.30), and GA fair weights with an
  8-second minimum green. All others use a 4-second minimum green. The maximum
  green is 15 seconds, and yellow and all-red are 1 second each.
- Traffic: the four synthetic scenarios with seeds 7000–7009, giving 40 traces
  per condition. These seeds were not used for GA training (5100–5102) or any
  earlier evaluation (6200–6203, 6300–6309).
- Density: 1x, 2x, and 3x the normal arrival probabilities. Probabilities are
  capped at one arrival per approach per second. Only the 3x east-west burst
  reaches the cap (0.45 × 3 is capped at 1.0).
- Run lengths: 300 and 900 simulated seconds. That gives six conditions and 240
  traces per controller.
- Within a condition, every controller runs on the same traces, and every
  penalty scores the same simulation results.
- Fitness = (served waiting seconds + leftover penalty) / vehicles arrived +
  0.25 × average longest wait. Lower is better. With the "Flat 10 s" penalty
  this is the current GA fitness.
- Penalties per vehicle still waiting at the end: none; a flat 10 s; a flat
  30 s; and "wait so far", the time that vehicle had already waited.

### Results

Default adaptive and GA fair weights gave identical results on every one of the
240 traces, so they share a row. **Bold** marks the lowest fitness in each
condition and penalty column.

| Condition | Controller | Arrived | Served | Left | Avg wait (s) | Avg peak queue | No penalty | Flat 10 s | Flat 30 s | Wait so far |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 300 s, 1x | Fixed-time | 7,705 | 7,569 | 136 | 3.13 | 8.8 | 5.147 | 5.324 | 5.677 | 5.216 |
|  | Default adaptive = GA fair weights | 7,705 | 7,642 | 63 | 2.78 | 8.6 | 4.768 | 4.850 | **5.014** | 4.792 |
|  | GA queue-only | 7,705 | 7,628 | 77 | 2.61 | 8.4 | **4.727** | **4.827** | 5.027 | **4.762** |
|  | GA fair, 8 s min green | 7,705 | 7,617 | 88 | 3.93 | 11.0 | 6.894 | 7.008 | 7.237 | 6.942 |
| 300 s, 2x | Fixed-time | 15,422 | 15,107 | 315 | 6.29 | 24.4 | 10.976 | 11.180 | 11.588 | 11.082 |
|  | Default adaptive = GA fair weights | 15,422 | 15,271 | 151 | 3.65 | 14.6 | 6.151 | 6.249 | 6.445 | 6.185 |
|  | GA queue-only | 15,422 | 15,276 | 146 | 3.46 | 14.1 | **6.042** | **6.137** | **6.326** | **6.073** |
|  | GA fair, 8 s min green | 15,422 | 15,123 | 299 | 4.97 | 19.0 | 8.216 | 8.410 | 8.798 | 8.320 |
| 300 s, 3x | Fixed-time | 22,214 | 20,143 | 2,071 | 16.41 | 78.8 | 27.041 | 27.974 | 29.838 | 31.013 |
|  | Default adaptive = GA fair weights | 22,214 | 21,938 | 276 | 4.66 | 21.5 | 7.730 | 7.854 | 8.102 | 7.771 |
|  | GA queue-only | 22,214 | 21,941 | 273 | 4.44 | 20.4 | **7.500** | **7.622** | **7.868** | **7.539** |
|  | GA fair, 8 s min green | 22,214 | 21,728 | 486 | 6.20 | 27.6 | 10.216 | 10.435 | 10.873 | 10.335 |
| 900 s, 1x | Fixed-time | 22,842 | 22,725 | 117 | 3.21 | 9.7 | 5.314 | 5.365 | 5.467 | 5.334 |
|  | Default adaptive = GA fair weights | 22,842 | 22,802 | 40 | 2.81 | 9.5 | **4.884** | **4.901** | **4.936** | **4.889** |
|  | GA queue-only | 22,842 | 22,798 | 44 | 2.60 | 9.1 | 5.107 | 5.126 | 5.164 | 5.113 |
|  | GA fair, 8 s min green | 22,842 | 22,755 | 87 | 3.99 | 11.9 | 6.991 | 7.029 | 7.105 | 7.009 |
| 900 s, 2x | Fixed-time | 45,977 | 45,648 | 329 | 11.78 | 50.9 | 21.991 | 22.063 | 22.206 | 22.044 |
|  | Default adaptive = GA fair weights | 45,977 | 45,829 | 148 | 3.71 | 15.7 | 6.471 | 6.503 | 6.568 | 6.482 |
|  | GA queue-only | 45,977 | 45,852 | 125 | 3.52 | 15.3 | **6.409** | **6.436** | **6.490** | **6.418** |
|  | GA fair, 8 s min green | 45,977 | 45,729 | 248 | 5.00 | 20.6 | 8.481 | 8.535 | 8.642 | 8.509 |
| 900 s, 3x | Fixed-time | 66,457 | 60,697 | 5,760 | 44.21 | 218.6 | 73.699 | 74.566 | 76.299 | 84.993 |
|  | Default adaptive = GA fair weights | 66,457 | 66,160 | 297 | 4.69 | 22.8 | 8.089 | 8.134 | 8.223 | 8.106 |
|  | GA queue-only | 66,457 | 66,172 | 285 | 4.48 | 22.2 | **7.924** | **7.967** | **8.053** | **7.940** |
|  | GA fair, 8 s min green | 66,457 | 66,022 | 435 | 6.40 | 29.6 | 10.681 | 10.746 | 10.877 | 10.716 |

Trace by trace over all 240 traces, GA fair weights had lower fitness than
fixed-time on 197–210 traces, depending on the penalty, and higher on 18–28.
Against GA queue-only, GA fair weights had lower fitness on 90–93 traces and
higher on 134–137, with 13 ties.

### What the results show

1. **The GA's current weights behave exactly like the hand-written default
   weights.** GA fair weights (0.70 / 0.30) and default adaptive (0.57 / 0.43)
   produced identical results on all 240 traces. The same holds on the 20
   traces (seeds 6300–6304) used by `optimization/evaluate_controllers.py`,
   where both score 4.946. Both
   weight sets score each phase by queue length plus a small bonus for the
   oldest wait (oldest wait ÷ 10). That bonus settles close calls the same way
   for both, and in these traces it was never large enough to make them choose
   differently. In this experiment, the current GA selection gives no
   measurable improvement over the hand-written adaptive controller.
2. **Adaptive control with a 4-second minimum green beat fixed-time, and the
   gap grows with density.** Every adaptive controller with a 4-second minimum
   green had lower fitness than fixed-time in all six conditions under all four
   penalties. At 3x traffic, fixed-time left 2,071 of 22,214 vehicles waiting at
   300 s and 5,760 of 66,457 at 900 s. The default and GA fair weights left 276
   and 297. With an 8-second minimum green, adaptive control scored worse than
   fixed-time at 1x traffic and better at 2x and 3x.
3. **GA queue-only usually scored best, but by small margins and not
   everywhere.** It had the lowest pooled fitness in five of the six
   conditions, 0.5–3.0% below default/GA fair weights with the flat 10 s
   penalty. At 900 s and 1x traffic it scored 4.6% worse, because its longest
   waits were higher (10.1 s against 8.3 s). Trace by trace it was better more
   often than not, but not consistently.
4. **The 8-second minimum green was worse than every 4-second adaptive
   controller in every condition**, which agrees with the earlier sensitivity
   experiment.
5. **The penalty choice rarely changed the ranking.** The lowest-fitness
   controller changed in only 1 of the 24 condition and penalty combinations:
   300 s, 1x, flat 30 s. The 4-second adaptive controllers leave similar, small
   numbers of vehicles, and those vehicles had mostly just arrived: on average
   they had waited 2.9–3.8 s. So any of these penalties adds about the same
   amount to each controller.
6. **A flat penalty can misjudge leftover vehicles.** For the 4-second
   adaptive controllers, a flat 10 s or 30 s charge is more than the 3–4 s those
   vehicles had actually waited. For a controller that has fallen behind, it
   is far less: fixed-time's leftover vehicles at 900 s and 3x had already
   waited 130 s on average. "Wait so far" charges the actual delay, which is why
   it scores that case 84.993 rather than 74.566. Using it would not change any
   other conclusion here.

### What the results do not show

- The GA was not retrained for each penalty or for denser traffic. All
  GA-derived weights came from earlier searches at 1x traffic, 300-second runs,
  and the flat 10 s fitness. Whether a GA trained with another penalty or
  denser traffic would choose different weights is untested.
- Differences between the 4-second adaptive controllers are small (at most
  about 5%), and no statistical significance test was run.
- Denser traffic scales the existing scenario patterns. It does not add new
  demand shapes, and at 3x the east-west burst hits the one-arrival-per-second
  cap. Longer runs stretch the same patterns over 900 seconds rather than
  modelling a longer real-world period.
- All traffic is synthetic. Turning movements, pedestrians, emergency
  vehicles, and sensor noise are outside the model, so these results do not
  predict real-world intersection performance.
