import argparse
import random

from simulation.arrivals import SCENARIOS, generate_arrivals
from simulation.intersection import simulate

DEFAULT_MIN_GREEN = 4
BASELINE = (0.7, 0.3, DEFAULT_MIN_GREEN)
# Keep queue length as the dominant signal; wait age is a bounded bonus.
WEIGHT_LIMITS = (0.7, 1.0)
MIN_GREEN_LIMITS = (4, 12)
TRAINING_SEEDS = (0, 1, 2)
MAX_WAIT_FITNESS_WEIGHT = 0.25


def make_training_traces(run_seconds, seed):
    traces = []

    for scenario in SCENARIOS:
        for seed_offset in TRAINING_SEEDS:
            arrivals_by_second = {}
            trace_seed = seed + seed_offset

            for second, approach in generate_arrivals(
                scenario, run_seconds, trace_seed
            ):
                arrivals_by_second.setdefault(second, []).append(approach)

            traces.append((scenario, trace_seed, arrivals_by_second))

    return traces


def evaluate(weights, traces, run_seconds):
    queue_weight, wait_weight, min_green = weights
    arrived = 0
    served = 0
    remaining = 0
    total_wait_seconds = 0
    total_trace_max_wait_seconds = 0

    for _, _, arrivals_by_second in traces:
        result = simulate(
            arrivals_by_second,
            run_seconds,
            adaptive=True,
            queue_weight=queue_weight,
            wait_weight=wait_weight,
            green_seconds=min_green,
            show_events=False,
        )
        arrived += result["arrived"]
        served += result["served"]
        remaining += result["remaining"]
        total_wait_seconds += result["total_wait_seconds"]
        total_trace_max_wait_seconds += result["max_wait_seconds"]

    average_served_wait = total_wait_seconds / served if served else 0.0
    average_max_wait = (
        total_trace_max_wait_seconds / len(traces) if traces else 0.0
    )
    fitness = (
        total_wait_seconds / arrived
        + 10 * remaining / arrived
        + MAX_WAIT_FITNESS_WEIGHT * average_max_wait
        if arrived
        else 0.0
    )

    return {
        "fitness": fitness,
        "average_served_wait": average_served_wait,
        "average_max_wait": average_max_wait,
        "arrived": arrived,
        "served": served,
        "remaining": remaining,
    }


def create_population(size, generator):
    population = [BASELINE]

    while len(population) < size:
        queue_weight = generator.uniform(*WEIGHT_LIMITS)
        min_green = generator.randint(*MIN_GREEN_LIMITS)
        population.append((queue_weight, 1 - queue_weight, min_green))

    return population


def select_parent(scored_population, generator):
    group = generator.sample(scored_population, 3)
    return min(group, key=lambda item: item[0])[1]


def make_child(first, second, mutation_rate, generator):
    blend = generator.random()
    queue_weight = blend * first[0] + (1 - blend) * second[0]

    if generator.random() < mutation_rate:
        queue_weight += generator.gauss(0, 0.15)

    queue_weight = max(
        WEIGHT_LIMITS[0], min(WEIGHT_LIMITS[1], queue_weight)
    )
    wait_weight = 1 - queue_weight

    green_blend = blend * first[2] + (1 - blend) * second[2]
    if generator.random() < mutation_rate:
        green_blend += generator.gauss(0, 1.5)
    min_green = round(
        max(MIN_GREEN_LIMITS[0], min(MIN_GREEN_LIMITS[1], green_blend))
    )
    return queue_weight, wait_weight, min_green


def search(run_seconds, population_size, generations, seed, mutation_rate):
    generator = random.Random(seed)
    traces = make_training_traces(run_seconds, seed)
    population = create_population(population_size, generator)
    elite_count = max(1, population_size // 10)
    best_weights = BASELINE
    best_result = evaluate(BASELINE, traces, run_seconds)

    for generation in range(1, generations + 1):
        scored_population = [
            (evaluate(weights, traces, run_seconds)["fitness"], weights)
            for weights in population
        ]
        scored_population.sort(key=lambda item: item[0])

        if scored_population[0][0] < best_result["fitness"]:
            best_weights = scored_population[0][1]
            best_result = evaluate(best_weights, traces, run_seconds)

        print(
            f"Generation {generation}: "
            f"best fitness {scored_population[0][0]:.3f}"
        )

        next_population = [
            weights for _, weights in scored_population[:elite_count]
        ]

        while len(next_population) < population_size:
            first = select_parent(scored_population, generator)
            second = select_parent(scored_population, generator)
            next_population.append(
                make_child(first, second, mutation_rate, generator)
            )

        population = next_population

    final_population = [
        (evaluate(weights, traces, run_seconds)["fitness"], weights)
        for weights in population
    ]
    final_population.sort(key=lambda item: item[0])

    if final_population[0][0] < best_result["fitness"]:
        best_weights = final_population[0][1]
        best_result = evaluate(best_weights, traces, run_seconds)

    return traces, best_weights, best_result


def main():
    parser = argparse.ArgumentParser(
        description="Search adaptive traffic policy weights with a Genetic Algorithm."
    )
    parser.add_argument("--seconds", type=int, default=300)
    parser.add_argument("--population", type=int, default=20)
    parser.add_argument("--generations", type=int, default=20)
    parser.add_argument("--seed", type=int, default=5100)
    parser.add_argument("--mutation-rate", type=float, default=0.2)
    args = parser.parse_args()

    if args.seconds < 1:
        parser.error("Run duration must be positive.")
    if args.population < 4:
        parser.error("Population must contain at least four candidates.")
    if args.generations < 1:
        parser.error("Generation count must be positive.")
    if not 0 <= args.mutation_rate <= 1:
        parser.error("Mutation rate must be between zero and one.")

    traces, best_weights, best_result = search(
        args.seconds,
        args.population,
        args.generations,
        args.seed,
        args.mutation_rate,
    )
    baseline_result = evaluate(BASELINE, traces, args.seconds)

    print(f"Training traces: {len(traces)}")
    print(
        f"Baseline weights: queue={BASELINE[0]:.2f}, "
        f"wait={BASELINE[1]:.2f}, min green={BASELINE[2]} s"
    )
    print(f"Baseline fitness: {baseline_result['fitness']:.3f}")
    print(
        f"Best GA weights: queue={best_weights[0]:.2f}, "
        f"wait={best_weights[1]:.2f}, min green={best_weights[2]} s"
    )
    print(f"Best GA fitness: {best_result['fitness']:.3f}")
    print(
        f"Average served wait: "
        f"{best_result['average_served_wait']:.2f} seconds"
    )
    print(
        f"Average per-run longest wait: "
        f"{best_result['average_max_wait']:.2f} seconds"
    )
    print(
        f"Cars remaining: {best_result['remaining']} of "
        f"{best_result['arrived']} arrived"
    )


if __name__ == "__main__":
    main()
