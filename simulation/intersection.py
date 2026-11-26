import csv

green_seconds = 4
yellow_seconds = 1
all_red_seconds = 1
run_seconds = 24

cycle_seconds = 2 * (green_seconds + yellow_seconds + all_red_seconds)
east_west_green_start = green_seconds + yellow_seconds + all_red_seconds
east_west_green_end = east_west_green_start + green_seconds

routes = {
    "N": "S",
    "S": "N",
    "E": "W",
    "W": "E",
}

queues = {
    "N": [],
    "S": [],
    "E": [],
    "W": [],
}

arrivals_by_second = {}

with open("data/example_arrivals.csv", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        arrival_second = int(row["second"])
        approach = row["approach"]
        arrivals_by_second.setdefault(arrival_second, []).append(approach)

for second in range(run_seconds):
    for approach in arrivals_by_second.get(second, []):
        queues[approach].append(second)

    cycle_position = second % cycle_seconds

    if cycle_position < green_seconds:
        green_approaches = ["N", "S"]
    elif east_west_green_start <= cycle_position < east_west_green_end:
        green_approaches = ["E", "W"]
    else:
        green_approaches = []

    for approach in green_approaches:
        if queues[approach]:
            arrival_second = queues[approach].pop(0)
            destination = routes[approach]
            wait_seconds = second - arrival_second

            print(
                f"Second {second}: car goes {approach} to {destination}, "
                f"waited {wait_seconds} seconds"
            )

for approach, queue in queues.items():
    print(f"{approach} queue at the end: {len(queue)}")
