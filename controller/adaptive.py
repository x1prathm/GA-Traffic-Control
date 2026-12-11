DEFAULT_MAX_GREEN_SECONDS = 15
# A ten-second wait contributes one vehicle-equivalent before its weight is
# applied. This keeps queue size as the primary signal while letting age break
# close decisions in favor of vehicles that have waited longer.
WAIT_AGE_SCALE_SECONDS = 10


def score_phase(approaches, queues, current_second, queue_weight, wait_weight):
    waiting_vehicles = []

    for approach in approaches:
        waiting_vehicles.extend(queues[approach])

    if not waiting_vehicles:
        return 0.0

    queue_length = len(waiting_vehicles)
    oldest_wait = current_second - min(waiting_vehicles)

    wait_age_bonus = oldest_wait / WAIT_AGE_SCALE_SECONDS
    return queue_weight * queue_length + wait_weight * wait_age_bonus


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


def choose_next_phase(
    queues,
    current_second,
    current_phase,
    green_elapsed,
    min_green_seconds,
    max_green_seconds,
    queue_weight=2.0,
    wait_weight=1.5,
):
    if green_elapsed < min_green_seconds:
        return current_phase

    other_phase = "EW" if current_phase == "NS" else "NS"
    other_approaches = ("E", "W") if other_phase == "EW" else ("N", "S")
    if green_elapsed >= max_green_seconds and any(
        queues[approach] for approach in other_approaches
    ):
        return other_phase

    return choose_phase(
        queues,
        current_second,
        current_phase,
        queue_weight,
        wait_weight,
    )
