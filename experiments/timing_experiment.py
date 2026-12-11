import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from simulation.arrivals import SCENARIOS, generate_arrivals  # noqa: E402
from simulation.intersection import simulate  # noqa: E402

GREEN_VALUES = range(4, 13)
SEEDS = range(6300, 6310)
RUN_SECONDS = 300
GA_WEIGHTS = (1.0, 0.0)

def main():
    print("Minimum Green Timing Experiment")
    print(f"Duration: {RUN_SECONDS} seconds")
    print(f"Seeds: {len(SEEDS)}")
    print(f"Scenarios: {len(SCENARIOS)}")
    print()

    overall = {}

    for green in GREEN_VALUES:
        arrived = served = remaining = total_wait = 0

        for scenario in SCENARIOS:
            for seed in SEEDS:
                arrivals = {}

                for second, approach in generate_arrivals(
                    scenario, RUN_SECONDS, seed
                ):
                    arrivals.setdefault(second, []).append(approach)

                result = simulate(
                    arrivals,
                    RUN_SECONDS,
                    adaptive=True,
                    queue_weight=GA_WEIGHTS[0],
                    wait_weight=GA_WEIGHTS[1],
                    green_seconds=green,
                    show_events=False,
                )

                arrived += result["arrived"]
                served += result["served"]
                remaining += result["remaining"]
                total_wait += result["total_wait_seconds"]

        fitness = (
            (total_wait + 10 * remaining) / arrived if arrived else 0
        )
        average_wait = total_wait / served if served else 0

        overall[green] = fitness

        print(
            f"Minimum green: {green:2d}s | "
            f"Arrived: {arrived:5d} | "
            f"Served: {served:5d} | "
            f"Left: {remaining:5d} | "
            f"Average served wait: {average_wait:6.2f}s | "
            f"Fitness: {fitness:7.3f}"
        )

    best = min(overall, key=overall.get)

    print()
    print(f"Best minimum green: {best} seconds")
    print(f"Best fitness: {overall[best]:.3f}")


if __name__ == "__main__":
    main()
