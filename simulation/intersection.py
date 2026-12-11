import argparse
import csv
from pathlib import Path

from controller.adaptive import DEFAULT_MAX_GREEN_SECONDS, choose_next_phase

APPROACHES = ("N", "S", "E", "W")
LANES_PER_APPROACH = 2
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


def simulate(
    arrivals_by_second,
    run_seconds,
    green_seconds=4,
    adaptive=False,
    queue_weight=2.0,
    wait_weight=1.5,
    show_events=True,
    max_green_seconds=None,
):
    if max_green_seconds is None:
        max_green_seconds = max(green_seconds, DEFAULT_MAX_GREEN_SECONDS)
    if max_green_seconds < green_seconds:
        raise ValueError(
            "Maximum green duration must be at least the minimum duration."
        )

    yellow_seconds = 1
    all_red_seconds = 1
    cycle_seconds = 2 * (green_seconds + yellow_seconds + all_red_seconds)
    east_west_green_start = green_seconds + yellow_seconds + all_red_seconds
    east_west_green_end = east_west_green_start + green_seconds

    queues = {approach: [] for approach in APPROACHES}
    wait_times = []
    peak_queue = 0
    arrived_cars = sum(len(approaches) for approaches in arrivals_by_second.values())
    current_phase = "NS"
    signal_state = "green"
    green_elapsed = 0
    transition_elapsed = 0
    next_phase = None

    for second in range(run_seconds):
        for approach in arrivals_by_second.get(second, []):
            queues[approach].append(second)

        if adaptive:
            if signal_state == "green":
                requested_phase = choose_next_phase(
                    queues,
                    second,
                    current_phase,
                    green_elapsed,
                    green_seconds,
                    max_green_seconds,
                    queue_weight,
                    wait_weight,
                )

                if requested_phase != current_phase:
                    next_phase = requested_phase
                    signal_state = "yellow"
                    transition_elapsed = 0

            if signal_state == "green":
                if current_phase == "NS":
                    green_approaches = ("N", "S")
                else:
                    green_approaches = ("E", "W")

                green_elapsed += 1
            elif signal_state == "yellow":
                green_approaches = ()
                transition_elapsed += 1

                if transition_elapsed >= yellow_seconds:
                    signal_state = "all-red"
                    transition_elapsed = 0
            else:
                green_approaches = ()
                transition_elapsed += 1

                if transition_elapsed >= all_red_seconds:
                    current_phase = next_phase
                    signal_state = "green"
                    green_elapsed = 0
                    transition_elapsed = 0
        else:
            cycle_position = second % cycle_seconds

            if cycle_position < green_seconds:
                green_approaches = ("N", "S")
            elif east_west_green_start <= cycle_position < east_west_green_end:
                green_approaches = ("E", "W")
            else:
                green_approaches = ()

        for approach in green_approaches:
            for _ in range(LANES_PER_APPROACH):
                if not queues[approach]:
                    break

                arrival_second = queues[approach].pop(0)
                destination = ROUTES[approach]
                wait_seconds = second - arrival_second
                wait_times.append(wait_seconds)

                if show_events:
                    print(
                        f"Second {second}: car goes {approach} to {destination}, "
                        f"waited {wait_seconds} seconds"
                    )

        queue_size = sum(len(queue) for queue in queues.values())
        peak_queue = max(peak_queue, queue_size)

    served_cars = len(wait_times)
    remaining_cars = sum(len(queue) for queue in queues.values())
    total_wait_seconds = sum(wait_times)
    average_wait_seconds = total_wait_seconds / served_cars if served_cars else 0.0
    remaining_waits = [
        run_seconds - arrival_second
        for queue in queues.values()
        for arrival_second in queue
    ]
    max_wait_seconds = max(wait_times + remaining_waits, default=0)

    return {
        "arrived": arrived_cars,
        "served": served_cars,
        "remaining": remaining_cars,
        "total_wait_seconds": total_wait_seconds,
        "average_wait_seconds": average_wait_seconds,
        "max_wait_seconds": max_wait_seconds,
        # Time already spent waiting by cars still queued when the run ends.
        "remaining_wait_seconds": sum(remaining_waits),
        "peak_queue": peak_queue,
    }


def main():
    parser = argparse.ArgumentParser(description="Run the intersection simulation.")
    parser.add_argument(
        "trace",
        nargs="?",
        default="data/example_arrivals.csv",
    )
    parser.add_argument("--seconds", type=int, default=24)
    parser.add_argument("--green", type=int, default=4)
    parser.add_argument("--max-green", type=int)
    parser.add_argument("--adaptive", action="store_true")
    parser.add_argument("--queue-weight", type=float, default=2.0)
    parser.add_argument("--wait-weight", type=float, default=1.5)
    args = parser.parse_args()

    max_green_seconds = (
        max(args.green, DEFAULT_MAX_GREEN_SECONDS)
        if args.max_green is None
        else args.max_green
    )
    if args.seconds < 1 or args.green < 1 or max_green_seconds < args.green:
        parser.error(
            "Run duration must be positive and max green must be at least --green."
        )
    if args.queue_weight < 0 or args.wait_weight < 0:
        parser.error("Adaptive weights cannot be negative.")

    try:
        arrivals = read_arrivals(Path(args.trace), args.seconds)
        results = simulate(
            arrivals,
            args.seconds,
            args.green,
            args.adaptive,
            args.queue_weight,
            args.wait_weight,
            max_green_seconds=max_green_seconds,
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"Cars arrived: {results['arrived']}")
    print(f"Cars served: {results['served']}")
    print(f"Cars remaining: {results['remaining']}")
    print(f"Total waiting time: {results['total_wait_seconds']} seconds")
    print(f"Average waiting time: {results['average_wait_seconds']:.1f} seconds")
    print(f"Longest waiting time: {results['max_wait_seconds']} seconds")
    print(f"Peak queue: {results['peak_queue']} cars")


if __name__ == "__main__":
    main()
