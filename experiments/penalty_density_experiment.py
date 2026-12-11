"""Compare penalties for vehicles left waiting, on denser traffic and longer runs.

For every traffic density and run length, all controllers are simulated on the
same seeded traces. Each controller's results are then scored with several
penalties for vehicles still waiting when the run ends. Only the penalty
changes between the fitness columns, so the columns can be compared directly.

Run from the project root:

    python -m experiments.penalty_density_experiment

Use --seeds to change how many seeds run per scenario (the same seeds are
used for every density, run length, controller, and penalty).
"""
import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from optimization.evaluate_controllers import CONTROLLERS  # noqa: E402
from optimization.genetic_algorithm import MAX_WAIT_FITNESS_WEIGHT  # noqa: E402
from simulation.arrivals import SCENARIOS, generate_arrivals  # noqa: E402
from simulation.intersection import simulate  # noqa: E402

# Traffic density multiplies every arrival probability; 1.0 is the original
# traffic. Probabilities are capped at one arrival per approach per second.
DENSITIES = (1.0, 2.0, 3.0)
RUN_LENGTHS = (300, 900)
# Fresh seeds that earlier experiments and GA training did not use.
FIRST_SEED = 7000
SEED_COUNT = 10

# Penalties for each vehicle still waiting when the run ends, in seconds.
PENALTIES = (
    ("none", "No penalty", "Leftover vehicles add nothing."),
    ("flat-10", "Flat 10 s", "10 s per leftover vehicle (the current GA fitness)."),
    ("flat-30", "Flat 30 s", "30 s per leftover vehicle."),
    (
        "wait-so-far",
        "Wait so far",
        "Each leftover vehicle adds the time it has already waited.",
    ),
)

# The GA's current selection, compared head-to-head with every other controller.
GA_CONTROLLER = "GA fair weights"


def penalty_seconds(penalty, remaining, remaining_wait_seconds):
    """Extra waiting seconds charged for vehicles left in the queues."""
    if penalty == "none":
        return 0
    if penalty == "flat-10":
        return 10 * remaining
    if penalty == "flat-30":
        return 30 * remaining
    if penalty == "wait-so-far":
        return remaining_wait_seconds
    raise ValueError(f"Unknown penalty: {penalty}")


def empty_totals():
    return {
        "arrived": 0,
        "served": 0,
        "remaining": 0,
        "total_wait": 0,
        "remaining_wait": 0,
        "longest_wait_total": 0,
        "peak_queue_total": 0,
        "traces": 0,
    }


def add_result(totals, result):
    totals["arrived"] += result["arrived"]
    totals["served"] += result["served"]
    totals["remaining"] += result["remaining"]
    totals["total_wait"] += result["total_wait_seconds"]
    totals["remaining_wait"] += result["remaining_wait_seconds"]
    totals["longest_wait_total"] += result["max_wait_seconds"]
    totals["peak_queue_total"] += result["peak_queue"]
    totals["traces"] += 1


def fitness(totals, penalty):
    """Same shape as the GA fitness, with the leftover-vehicle penalty swapped.

    (served waiting time + leftover penalty) / vehicles arrived
    + 0.25 x average longest wait per trace. Lower is better.
    """
    if not totals["arrived"]:
        return 0.0
    leftover = penalty_seconds(
        penalty, totals["remaining"], totals["remaining_wait"]
    )
    average_longest_wait = totals["longest_wait_total"] / totals["traces"]
    return (
        (totals["total_wait"] + leftover) / totals["arrived"]
        + MAX_WAIT_FITNESS_WEIGHT * average_longest_wait
    )


def make_trace(scenario, run_seconds, seed, density):
    arrivals = {}
    for second, approach in generate_arrivals(scenario, run_seconds, seed, density):
        arrivals.setdefault(second, []).append(approach)
    return arrivals


def run_condition(run_seconds, density, seeds):
    """Simulate every controller on the same traces for one condition."""
    pooled = {name: empty_totals() for name, _, _, _ in CONTROLLERS}
    per_trace = {name: [] for name, _, _, _ in CONTROLLERS}

    for scenario in SCENARIOS:
        for seed in seeds:
            arrivals = make_trace(scenario, run_seconds, seed, density)
            for name, adaptive, weights, min_green in CONTROLLERS:
                result = simulate(
                    arrivals,
                    run_seconds,
                    adaptive=adaptive,
                    queue_weight=weights[0],
                    wait_weight=weights[1],
                    green_seconds=min_green,
                    show_events=False,
                )
                trace_totals = empty_totals()
                add_result(trace_totals, result)
                add_result(pooled[name], result)
                per_trace[name].append(trace_totals)

    return pooled, per_trace


def print_table(headers, rows, align_left=1):
    widths = [
        max(len(str(cell)) for cell in column) for column in zip(headers, *rows)
    ]

    def line(cells):
        padded = [
            str(cell).ljust(width) if index < align_left else str(cell).rjust(width)
            for index, (cell, width) in enumerate(zip(cells, widths))
        ]
        return "| " + " | ".join(padded) + " |"

    print(line(headers))
    print(
        "| "
        + " | ".join(
            "-" * width if index < align_left else "-" * (width - 1) + ":"
            for index, width in enumerate(widths)
        )
        + " |"
    )
    for row in rows:
        print(line(row))


def condition_label(run_seconds, density):
    return f"{run_seconds} s, {density:g}x traffic"


def print_condition(run_seconds, density, pooled):
    names = [name for name, _, _, _ in CONTROLLERS]
    traces = pooled[names[0]]["traces"]
    print(f"\n### {condition_label(run_seconds, density)} ({traces} traces)\n")

    scores = {
        name: {key: fitness(pooled[name], key) for key, _, _ in PENALTIES}
        for name in names
    }
    # Every controller tied for the lowest fitness counts as best.
    best = {}
    for key, _, _ in PENALTIES:
        lowest = min(scores[name][key] for name in names)
        best[key] = [name for name in names if scores[name][key] - lowest < 1e-9]

    traffic_rows = []
    fitness_rows = []
    for name in names:
        totals = pooled[name]
        average_wait = totals["total_wait"] / totals["served"] if totals["served"] else 0.0
        average_longest = totals["longest_wait_total"] / totals["traces"]
        average_peak = totals["peak_queue_total"] / totals["traces"]
        leftover_waited = (
            f"{totals['remaining_wait'] / totals['remaining']:.1f}"
            if totals["remaining"]
            else "-"
        )
        traffic_rows.append(
            [
                name,
                f"{totals['arrived']:,}",
                f"{totals['served']:,}",
                f"{totals['remaining']:,}",
                f"{average_wait:.2f}",
                f"{average_longest:.1f}",
                f"{average_peak:.1f}",
                leftover_waited,
            ]
        )
        fitness_rows.append(
            [name]
            + [
                f"{scores[name][key]:.3f}{' *' if name in best[key] else '  '}"
                for key, _, _ in PENALTIES
            ]
        )

    print_table(
        [
            "Controller",
            "Arrived",
            "Served",
            "Left",
            "Avg wait (s)",
            "Longest wait (s)",
            "Peak queue",
            "Left cars had waited (s)",
        ],
        traffic_rows,
    )
    print("\nFitness by leftover-vehicle penalty (lower is better, * = lowest):\n")
    print_table(["Controller"] + [label for _, label, _ in PENALTIES], fitness_rows)
    return best


def paired_record(per_trace, first, second, penalty):
    """Count traces where `first` scores lower, equal, or higher than `second`."""
    wins = ties = losses = 0
    for a, b in zip(per_trace[first], per_trace[second]):
        difference = fitness(a, penalty) - fitness(b, penalty)
        if abs(difference) < 1e-9:
            ties += 1
        elif difference < 0:
            wins += 1
        else:
            losses += 1
    return wins, ties, losses


def main():
    parser = argparse.ArgumentParser(
        description="Compare leftover-vehicle penalties on denser traffic and longer runs."
    )
    parser.add_argument("--first-seed", type=int, default=FIRST_SEED)
    parser.add_argument(
        "--seeds",
        type=int,
        default=SEED_COUNT,
        help="seeds per scenario, used for every condition",
    )
    args = parser.parse_args()
    if args.seeds < 1:
        parser.error("Seed count must be positive.")

    names = [name for name, _, _, _ in CONTROLLERS]
    if GA_CONTROLLER not in names:
        parser.error(f"Controller '{GA_CONTROLLER}' is missing from CONTROLLERS.")
    seeds = range(args.first_seed, args.first_seed + args.seeds)

    print("## Leftover-vehicle penalty and traffic density experiment\n")
    print(f"- Densities: {', '.join(f'{d:g}x' for d in DENSITIES)} the original arrival probabilities")
    print(f"- Run lengths: {', '.join(f'{s} s' for s in RUN_LENGTHS)}")
    print(f"- Scenarios: {', '.join(SCENARIOS)}")
    print(f"- Seeds: {seeds.start}-{seeds.stop - 1} ({len(seeds)} per scenario, "
          f"{len(seeds) * len(SCENARIOS)} traces per condition)")
    print("- Every controller and penalty uses the same traces within a condition.")
    print(f"- Fitness = (served waiting s + leftover penalty) / arrived "
          f"+ {MAX_WAIT_FITNESS_WEIGHT} x average longest wait. Lower is better.")
    for _, label, description in PENALTIES:
        print(f"  - {label}: {description}")
    print("- Avg wait is for served vehicles. Longest wait and peak queue are "
          "averaged over traces.")
    print("- 'Left cars had waited' is the average time leftover vehicles had "
          "already waited when the run ended.")

    winners = []
    paired = {
        other: {key: [0, 0, 0] for key, _, _ in PENALTIES}
        for other in names
        if other != GA_CONTROLLER
    }
    total_traces = 0
    for run_seconds in RUN_LENGTHS:
        for density in DENSITIES:
            pooled, per_trace = run_condition(run_seconds, density, seeds)
            best = print_condition(run_seconds, density, pooled)
            winners.append((condition_label(run_seconds, density), best))
            total_traces += len(per_trace[GA_CONTROLLER])
            for other in paired:
                for key, _, _ in PENALTIES:
                    record = paired_record(per_trace, GA_CONTROLLER, other, key)
                    for index, count in enumerate(record):
                        paired[other][key][index] += count

    print("\n### Lowest pooled fitness in each condition\n")
    print_table(
        ["Condition"] + [label for _, label, _ in PENALTIES],
        [
            [label] + [" / ".join(best[key]) for key, _, _ in PENALTIES]
            for label, best in winners
        ],
        align_left=len(PENALTIES) + 1,
    )

    print(f"\n### {GA_CONTROLLER} against each controller, trace by trace\n")
    print(f"Wins-ties-losses for {GA_CONTROLLER} over all {total_traces} traces "
          "(a win means a lower fitness on the same trace).\n")
    print_table(
        [f"{GA_CONTROLLER} vs"] + [label for _, label, _ in PENALTIES],
        [
            [other] + ["-".join(str(n) for n in paired[other][key]) for key, _, _ in PENALTIES]
            for other in paired
        ],
    )


if __name__ == "__main__":
    main()
