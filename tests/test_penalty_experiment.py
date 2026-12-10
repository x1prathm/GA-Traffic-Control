import csv
import unittest
from pathlib import Path

from experiments.penalty_density_experiment import (
    add_result,
    empty_totals,
    fitness,
    penalty_seconds,
)
from simulation.arrivals import generate_arrivals
from simulation.intersection import simulate

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TrafficDensityTests(unittest.TestCase):
    def test_default_density_reproduces_the_saved_balanced_trace(self):
        # data/balanced.csv was generated with: balanced --seconds 300 --seed 5100
        with open(PROJECT_ROOT / "data" / "balanced.csv", newline="") as file:
            saved = [(int(row["second"]), row["approach"]) for row in csv.DictReader(file)]

        self.assertEqual(list(generate_arrivals("balanced", 300, 5100)), saved)

    def test_higher_density_adds_arrivals(self):
        normal = list(generate_arrivals("rush-hour", 300, 7000))
        dense = list(generate_arrivals("rush-hour", 300, 7000, density=2.0))

        self.assertGreater(len(dense), len(normal))
        # The same random draws are used, so every original arrival remains.
        self.assertTrue(set(normal) <= set(dense))

    def test_density_is_capped_at_one_arrival_per_approach_per_second(self):
        arrivals = list(generate_arrivals("balanced", 50, 1, density=100))

        self.assertEqual(len(arrivals), 4 * 50)

    def test_density_must_be_positive(self):
        with self.assertRaises(ValueError):
            list(generate_arrivals("balanced", 10, 1, density=0))


class LeftoverPenaltyTests(unittest.TestCase):
    def test_remaining_wait_counts_time_already_spent_in_the_queue(self):
        # Fixed-time control gives North-South the first four seconds, so
        # East cars arriving at seconds 0 and 1 are still waiting at second 3.
        result = simulate({0: ["E"], 1: ["E"]}, 3, show_events=False)

        self.assertEqual(result["remaining"], 2)
        self.assertEqual(result["remaining_wait_seconds"], (3 - 0) + (3 - 1))

    def test_penalties_only_change_the_leftover_term(self):
        totals = empty_totals()
        add_result(
            totals,
            {
                "arrived": 4,
                "served": 2,
                "remaining": 2,
                "total_wait_seconds": 4,
                "remaining_wait_seconds": 5,
                "max_wait_seconds": 3,
                "peak_queue": 2,
            },
        )
        longest_wait_term = 0.25 * 3

        self.assertEqual(penalty_seconds("flat-30", 2, 5), 60)
        self.assertAlmostEqual(fitness(totals, "none"), 4 / 4 + longest_wait_term)
        self.assertAlmostEqual(fitness(totals, "flat-10"), 24 / 4 + longest_wait_term)
        self.assertAlmostEqual(fitness(totals, "flat-30"), 64 / 4 + longest_wait_term)
        self.assertAlmostEqual(fitness(totals, "wait-so-far"), 9 / 4 + longest_wait_term)


if __name__ == "__main__":
    unittest.main()
