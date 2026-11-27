def score_phase(approaches, queues, current_second, queue_weight, wait_weight):
    waiting_vehicles = []

    for approach in approaches:
        waiting_vehicles.extend(queues[approach])

    if not waiting_vehicles:
        return 0.0

    queue_length = len(waiting_vehicles)
    oldest_wait = current_second - min(waiting_vehicles)

    return queue_weight * queue_length + wait_weight * oldest_wait


def choose_phase(
    queues, current_second, current_phase, queue_weight=2.0, wait_weight=1.5
):

    north_south_score = score_phase(
        ("N", "S"), queues, current_second, queue_weight, wait_weight
    )

    east_west_score = score_phase(
        ("E", "W"), queues, current_second, queue_weight, wait_weight
    )

    if north_south_score > east_west_score:
        return "NS"
    if east_west_score > north_south_score:
        return "EW"

    return current_phase
