import argparse
import csv
from pathlib import Path


APPROACHES = ("N", "S", "E", "W")
ROUTES = {
    "N": "S",
    "S": "N",
    "E": "W",
    "W": "E",
}


def read_arrivals(file_path, run_seconds):
    arrivals_by_second = {}

    with open(file_path, newline="") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != ["second", "approach"]:
            raise ValueError("The CSV must have second,approach columns.")

        for row in reader:
            second = int(row["second"])
            approach = row["approach"]

            if second < 0 or second >= run_seconds:
                raise ValueError(f"Arrival second {second} is outside the run.")
            if approach not in APPROACHES:
                raise ValueError(f"Unknown approach: {approach}")

            arrivals_by_second.setdefault(second, []).append(approach)

    return arrivals_by_second


def simulate(arrivals_by_second, run_seconds, green_seconds=4):
    yellow_seconds = 1
    all_red_seconds = 1
    cycle_seconds = 2 * (green_seconds + yellow_seconds + all_red_seconds)
    east_west_green_start = green_seconds + yellow_seconds + all_red_seconds
    east_west_green_end = east_west_green_start + green_seconds

    queues = {approach: [] for approach in APPROACHES}
    wait_times = []
    peak_queue = 0
    arrived_cars = sum(len(approaches) for approaches in arrivals_by_second.values())

    for second in range(run_seconds):
        for approach in arrivals_by_second.get(second, []):
            queues[approach].append(second)

        cycle_position = second % cycle_seconds

        if cycle_position < green_seconds:
            green_approaches = ("N", "S")
        elif east_west_green_start <= cycle_position < east_west_green_end:
            green_approaches = ("E", "W")
        else:
            green_approaches = ()

        for approach in green_approaches:
            if queues[approach]:
                arrival_second = queues[approach].pop(0)
                destination = ROUTES[approach]
                wait_seconds = second - arrival_second
                wait_times.append(wait_seconds)

                print(
                    f"Second {second}: car goes {approach} to {destination}, "
                    f"waited {wait_seconds} seconds"
                )

        queue_size = sum(len(queue) for queue in queues.values())
        peak_queue = max(peak_queue, queue_size)

    served_cars = len(wait_times)
    remaining_cars = sum(len(queue) for queue in queues.values())
    total_wait_seconds = sum(wait_times)
    average_wait_seconds = (
        total_wait_seconds / served_cars if served_cars else 0.0
    )

    return {
        "arrived": arrived_cars,
        "served": served_cars,
        "remaining": remaining_cars,
        "total_wait_seconds": total_wait_seconds,
        "average_wait_seconds": average_wait_seconds,
        "peak_queue": peak_queue,
    }


def main():
    parser = argparse.ArgumentParser(description="Run the fixed-time intersection.")
    parser.add_argument(
        "trace",
        nargs="?",
        default="data/example_arrivals.csv",
    )
    parser.add_argument("--seconds", type=int, default=24)
    parser.add_argument("--green", type=int, default=4)
    args = parser.parse_args()

    if args.seconds < 1 or args.green < 1:
        parser.error("Run duration and green duration must be positive.")

    try:
        arrivals = read_arrivals(Path(args.trace), args.seconds)
        results = simulate(arrivals, args.seconds, args.green)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"Cars arrived: {results['arrived']}")
    print(f"Cars served: {results['served']}")
    print(f"Cars remaining: {results['remaining']}")
    print(f"Total waiting time: {results['total_wait_seconds']} seconds")
    print(f"Average waiting time: {results['average_wait_seconds']:.1f} seconds")
    print(f"Peak queue: {results['peak_queue']} cars")


if __name__ == "__main__":
    main()
