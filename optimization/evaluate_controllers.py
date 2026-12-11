import argparse

from simulation.arrivals import SCENARIOS, generate_arrivals
from simulation.intersection import simulate
from optimization.genetic_algorithm import MAX_WAIT_FITNESS_WEIGHT

BASELINE_WEIGHTS = (2.0 / 3.5, 1.5 / 3.5)
GA_WEIGHTS = (1.0, 0.0)
FAIR_GA_WEIGHTS = (0.7, 0.3)

# Sensitivity row: same GA weights with a longer minimum green (not GA-selected).
LONG_MIN_GREEN = 8
CONTROLLERS = (
    ("Fixed-time", False, BASELINE_WEIGHTS, 4),
    ("Default adaptive", True, BASELINE_WEIGHTS, 4),
    ("GA queue-only", True, GA_WEIGHTS, 4),
    ("GA fair weights", True, FAIR_GA_WEIGHTS, 4),
    (f"GA fair, {LONG_MIN_GREEN}s min", True, FAIR_GA_WEIGHTS, LONG_MIN_GREEN),
)


def empty_results():
    return {
        "arrived": 0,
        "served": 0,
        "remaining": 0,
        "total_wait": 0,
        "max_wait_total": 0,
        "peak_queue_total": 0,
        "traces": 0,
    }


def add_result(total, result):
    total["arrived"] += result["arrived"]
    total["served"] += result["served"]
    total["remaining"] += result["remaining"]
    total["total_wait"] += result["total_wait_seconds"]
    total["max_wait_total"] += result["max_wait_seconds"]
    total["peak_queue_total"] += result["peak_queue"]
    total["traces"] += 1


def fitness(result):
    if not result["arrived"]:
        return 0.0
    average_max_wait = (
        result["max_wait_total"] / result["traces"] if result["traces"] else 0.0
    )
    return (
        (result["total_wait"] + 10 * result["remaining"]) / result["arrived"]
        + MAX_WAIT_FITNESS_WEIGHT * average_max_wait
    )


def print_result(label, result):
    average_wait = result["total_wait"] / result["served"] if result["served"] else 0.0
    average_max_wait = result["max_wait_total"] / result["traces"] if result["traces"] else 0.0
    average_peak = result["peak_queue_total"] / result["traces"] if result["traces"] else 0.0
    print(
        f"{label:<22} {result['arrived']:>6} {result['served']:>6} "
        f"{result['remaining']:>6} {average_wait:>9.2f} {average_max_wait:>9.2f} "
        f"{average_peak:>9.2f} {fitness(result):>9.3f}"
    )


def evaluate(run_seconds, seeds):
    overall = {name: empty_results() for name, _, _, _ in CONTROLLERS}

    for scenario in SCENARIOS:
        scenario_results = {name: empty_results() for name, _, _, _ in CONTROLLERS}

        for seed in seeds:
            arrivals = {}
            for second, approach in generate_arrivals(scenario, run_seconds, seed):
                arrivals.setdefault(second, []).append(approach)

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
                add_result(scenario_results[name], result)
                add_result(overall[name], result)

        print(f"\n{scenario} ({len(seeds)} seeds)")
        print(f"{'Controller':<22} {'Arrived':>6} {'Served':>6} {'Left':>6} {'Avg wait':>9} {'Max wait':>9} {'Peak avg':>9} {'Fitness':>9}")
        for name, _, _, _ in CONTROLLERS:
            print_result(name, scenario_results[name])

    print(f"\nOverall ({len(SCENARIOS) * len(seeds)} traces)")
    print(f"{'Controller':<22} {'Arrived':>6} {'Served':>6} {'Left':>6} {'Avg wait':>9} {'Max wait':>9} {'Peak avg':>9} {'Fitness':>9}")
    for name, _, _, _ in CONTROLLERS:
        print_result(name, overall[name])


def main():
    parser = argparse.ArgumentParser(
        description="Compare fixed-time and adaptive traffic controllers on shared synthetic traces."
    )
    parser.add_argument("--seconds", type=int, default=300)
    parser.add_argument("--first-seed", type=int, default=6300)
    parser.add_argument("--seeds", type=int, default=5)
    args = parser.parse_args()

    if args.seconds < 1 or args.seeds < 1:
        parser.error("Run duration and seed count must be positive.")

    seeds = range(args.first_seed, args.first_seed + args.seeds)
    evaluate(args.seconds, seeds)


if __name__ == "__main__":
    main()
