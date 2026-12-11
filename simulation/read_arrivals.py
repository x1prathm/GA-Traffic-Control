import csv

queues = {
    "N": [],
    "S": [],
    "E": [],
    "W": [],
}

with open("data/example_arrivals.csv", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        approach = row["approach"]
        arrival_second = int(row["second"])
        queues[approach].append(arrival_second)

for approach, queue in queues.items():
    print(f"{approach} queue: {queue}")
