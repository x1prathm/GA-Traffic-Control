import io
import unittest
from contextlib import redirect_stdout

from controller.adaptive import choose_next_phase, score_phase
from simulation.intersection import simulate


def empty_queues():
    return {approach: [] for approach in ("N", "S", "E", "W")}


class SignalFairnessTests(unittest.TestCase):
    def test_wait_age_adds_a_small_scaled_bonus_to_queue_score(self):
        queues = empty_queues()
        queues["N"] = [0]
        queues["S"] = [8]

        score = score_phase(
            ("N", "S"), queues, current_second=20, queue_weight=1.0, wait_weight=1.0
        )

        # Two queued cars score 2; the oldest has waited 20 seconds, adding 2.
        self.assertEqual(score, 4.0)

    def test_minimum_green_prevents_an_early_phase_change(self):
        queues = empty_queues()
        queues["E"] = [0, 1, 2]

        phase = choose_next_phase(
            queues,
            current_second=3,
            current_phase="NS",
            green_elapsed=3,
            min_green_seconds=4,
            max_green_seconds=15,
        )

        self.assertEqual(phase, "NS")

    def test_waiting_opposing_phase_gets_green_at_maximum_cap(self):
        queues = empty_queues()
        queues["N"] = list(range(100))
        queues["E"] = [0]

        phase = choose_next_phase(
            queues,
            current_second=15,
            current_phase="NS",
            green_elapsed=15,
            min_green_seconds=4,
            max_green_seconds=15,
        )

        self.assertEqual(phase, "EW")

    def test_maximum_cap_does_not_switch_to_an_empty_phase(self):
        queues = empty_queues()
        queues["N"] = list(range(100))

        phase = choose_next_phase(
            queues,
            current_second=15,
            current_phase="NS",
            green_elapsed=15,
            min_green_seconds=4,
            max_green_seconds=15,
        )

        self.assertEqual(phase, "NS")

    def test_yellow_and_all_red_complete_before_opposing_traffic_moves(self):
        arrivals = {0: ["N"] * 100 + ["E"]}
        output = io.StringIO()

        with redirect_stdout(output):
            simulate(
                arrivals,
                run_seconds=12,
                adaptive=True,
                green_seconds=4,
                show_events=True,
                max_green_seconds=6,
            )

        east_service_seconds = [
            int(line.split()[1].rstrip(":"))
            for line in output.getvalue().splitlines()
            if "car goes E to W" in line
        ]

        # The cap is reached after six NS green seconds. The next two seconds
        # are yellow and all-red, so EW first serves a vehicle on second 8.
        self.assertEqual(east_service_seconds, [8])

    def test_max_wait_includes_cars_still_queued_at_simulation_end(self):
        result = simulate(
            {9: ["E"]},
            run_seconds=10,
            adaptive=True,
            show_events=False,
        )

        self.assertEqual(result["max_wait_seconds"], 1)


if __name__ == "__main__":
    unittest.main()
