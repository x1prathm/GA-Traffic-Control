import argparse
import csv
import random
import sys


APPROACHES = ("N", "S", "E", "W")
SCENARIOS = ("balanced", "north-south-heavy", "east-west-burst", "rush-hour")


def generate_arrivals(scenario, run_seconds, seed, density=1.0):
    """Yield (second, approach) arrivals for a seeded synthetic scenario.

    `density` multiplies every arrival probability (capped at one arrival per
    approach per second). The default of 1.0 gives the original traces.
    """
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario}")
    if run_seconds < 1:
        raise ValueError("Run duration must be positive.")
    if density <= 0:
        raise ValueError("Traffic density must be positive.")

    generator = random.Random(seed)

    for second in range(run_seconds):
        north_south_rate = 0.12
        east_west_rate = 0.12

        if scenario == "north-south-heavy":
            north_south_rate = 0.32
            east_west_rate = 0.08
        elif scenario == "rush-hour":
            if second < run_seconds // 3:
                north_south_rate = 0.08
                east_west_rate = 0.08
            elif second < 2 * run_seconds // 3:
                north_south_rate = 0.28
                east_west_rate = 0.16
            else:
                north_south_rate = 0.14
                east_west_rate = 0.12
        elif scenario == "east-west-burst":
            if run_seconds // 3 <= second < 2 * run_seconds // 3:
                east_west_rate = 0.45

        for approach in APPROACHES:
            if approach in ("N", "S"):
                arrival_rate = north_south_rate
            else:
                arrival_rate = east_west_rate

            if generator.random() < min(1.0, arrival_rate * density):
                yield second, approach


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic arrivals.")
    parser.add_argument("scenario", choices=SCENARIOS)
    parser.add_argument("--seconds", type=int, default=300)
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args()

    if args.seconds < 1:
        parser.error("Run duration must be positive.")

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("second", "approach"))
    writer.writerows(generate_arrivals(args.scenario, args.seconds, args.seed))


if __name__ == "__main__":
    main()
