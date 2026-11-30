import argparse
import time
import tkinter as tk
from pathlib import Path

from simulation.arrivals import SCENARIOS, generate_arrivals
from simulation.intersection import APPROACHES, ROUTES, read_arrivals


class IntersectionView:
    def __init__(self, root, arrivals, run_seconds, green_seconds):
        self.root = root
        self.arrivals = arrivals
        self.run_seconds = run_seconds
        self.green_seconds = green_seconds
        self.yellow_seconds = 1
        self.all_red_seconds = 1
        self.cycle_seconds = 2 * (green_seconds + 2)
        self.queues = {approach: [] for approach in APPROACHES}
        self.moving_cars = []
        self.next_second = 0
        self.current_second = 0
        self.served = 0
        self.arrived = 0
        self.total_wait = 0
        self.peak_queue = 0
        self.start_time = None
        self.animation_job = None

        self.root.title("GA Traffic Control — Intersection Simulation")
        self.root.configure(bg="#f3f4f6")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            root,
            width=820,
            height=570,
            bg="#f3f4f6",
            highlightthickness=0,
        )
        self.canvas.pack(padx=18, pady=(18, 8))

        controls = tk.Frame(root, bg="#f3f4f6")
        controls.pack(pady=(0, 16))
        self.start_button = tk.Button(
            controls, text="Start", width=12, command=self.start
        )
        self.start_button.pack(side=tk.LEFT, padx=6)
        self.reset_button = tk.Button(
            controls, text="Reset", width=12, command=self.reset
        )
        self.reset_button.pack(side=tk.LEFT, padx=6)

        self.draw(time.monotonic())

    def signal_for_second(self, second):
        position = second % self.cycle_seconds
        east_west_start = self.green_seconds + 2

        if position < self.green_seconds:
            return "North-South green", "NS"
        if position == self.green_seconds:
            return "North-South yellow", "NS-yellow"
        if position == self.green_seconds + 1:
            return "All-red", "all-red"
        if east_west_start <= position < east_west_start + self.green_seconds:
            return "East-West green", "EW"
        if position == east_west_start + self.green_seconds:
            return "East-West yellow", "EW-yellow"
        return "All-red", "all-red"

    def start(self):
        if self.start_time is not None or self.next_second >= self.run_seconds:
            return

        self.start_time = time.monotonic()
        self.start_button.configure(state=tk.DISABLED)
        self.animate()

    def reset(self):
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)

        self.queues = {approach: [] for approach in APPROACHES}
        self.moving_cars = []
        self.next_second = 0
        self.current_second = 0
        self.served = 0
        self.arrived = 0
        self.total_wait = 0
        self.peak_queue = 0
        self.start_time = None
        self.animation_job = None
        self.start_button.configure(state=tk.NORMAL, text="Start")
        self.draw(time.monotonic())

    def process_second(self, second, current_time):
        for approach in self.arrivals.get(second, []):
            self.queues[approach].append(second)
            self.arrived += 1

        _, phase = self.signal_for_second(second)
        green_approaches = {
            "NS": ("N", "S"),
            "EW": ("E", "W"),
        }.get(phase, ())

        for approach in green_approaches:
            if self.queues[approach]:
                arrival_second = self.queues[approach].pop(0)
                self.served += 1
                self.total_wait += second - arrival_second
                self.moving_cars.append(
                    {
                        "approach": approach,
                        "destination": ROUTES[approach],
                        "start_time": current_time,
                    }
                )

        queue_size = sum(len(queue) for queue in self.queues.values())
        self.peak_queue = max(self.peak_queue, queue_size)

    def animate(self):
        current_time = time.monotonic()
        elapsed = current_time - self.start_time
        target_second = min(int(elapsed), self.run_seconds - 1)

        while self.next_second <= target_second:
            self.current_second = self.next_second
            self.process_second(self.next_second, current_time)
            self.next_second += 1

        self.draw(current_time)

        if elapsed >= self.run_seconds + 0.9:
            self.start_time = None
            self.start_button.configure(state=tk.NORMAL, text="Finished")
            self.animation_job = None
            return

        self.animation_job = self.root.after(33, self.animate)

    def draw_signal(self, x, y, color):
        self.canvas.create_oval(
            x - 12,
            y - 12,
            x + 12,
            y + 12,
            fill=color,
            outline="#111827",
            width=2,
        )

    def draw_car(self, x, y, color, vertical):
        if vertical:
            bounds = (x - 8, y - 16, x + 8, y + 16)
        else:
            bounds = (x - 16, y - 8, x + 16, y + 8)

        self.canvas.create_rectangle(
            *bounds,
            fill=color,
            outline="#111827",
            width=1,
        )

    def draw_road(self):
        self.canvas.create_rectangle(300, 60, 520, 505, fill="#374151", outline="")
        self.canvas.create_rectangle(95, 175, 725, 395, fill="#374151", outline="")

        for y in range(72, 490, 36):
            self.canvas.create_line(410, y, 410, y + 18, fill="#f9fafb", width=3)
        for x in range(108, 715, 36):
            self.canvas.create_line(x, 284, x + 18, 284, fill="#f9fafb", width=3)

        self.canvas.create_line(300, 165, 350, 165, fill="#f9fafb", width=3)
        self.canvas.create_line(470, 165, 520, 165, fill="#f9fafb", width=3)
        self.canvas.create_line(300, 405, 350, 405, fill="#f9fafb", width=3)
        self.canvas.create_line(470, 405, 520, 405, fill="#f9fafb", width=3)
        self.canvas.create_line(290, 175, 290, 225, fill="#f9fafb", width=3)
        self.canvas.create_line(530, 175, 530, 225, fill="#f9fafb", width=3)
        self.canvas.create_line(290, 345, 290, 395, fill="#f9fafb", width=3)
        self.canvas.create_line(530, 345, 530, 395, fill="#f9fafb", width=3)

        self.canvas.create_text(410, 72, text="N", font=("Arial", 15, "bold"), fill="white")
        self.canvas.create_text(410, 493, text="S", font=("Arial", 15, "bold"), fill="white")
        self.canvas.create_text(105, 285, text="W", font=("Arial", 15, "bold"), fill="white")
        self.canvas.create_text(715, 285, text="E", font=("Arial", 15, "bold"), fill="white")

    def draw_signals(self, phase):
        north_south_color = "#22c55e" if phase == "NS" else "#eab308" if phase == "NS-yellow" else "#ef4444"
        east_west_color = "#22c55e" if phase == "EW" else "#eab308" if phase == "EW-yellow" else "#ef4444"

        self.draw_signal(390, 235, north_south_color)
        self.draw_signal(430, 335, north_south_color)
        self.draw_signal(350, 305, east_west_color)
        self.draw_signal(470, 265, east_west_color)

    def draw_queues(self):
        positions = {
            "N": (385, 146, 0, -22, True),
            "S": (435, 423, 0, 22, True),
            "W": (276, 255, -35, 0, False),
            "E": (544, 315, 35, 0, False),
        }
        colors = {"N": "#60a5fa", "S": "#a78bfa", "E": "#f472b6", "W": "#fb923c"}

        for approach, queue in self.queues.items():
            x, y, step_x, step_y, vertical = positions[approach]
            for index in range(min(len(queue), 4)):
                self.draw_car(
                    x + step_x * index,
                    y + step_y * index,
                    colors[approach],
                    vertical,
                )

    def draw_moving_cars(self, current_time):
        paths = {
            "N": ((385, 165), (385, 405), True),
            "S": ((435, 405), (435, 165), True),
            "W": ((290, 255), (530, 255), False),
            "E": ((530, 315), (290, 315), False),
        }
        colors = {"N": "#60a5fa", "S": "#a78bfa", "E": "#f472b6", "W": "#fb923c"}
        still_moving = []

        for car in self.moving_cars:
            progress = (current_time - car["start_time"]) / 0.85
            if progress >= 1:
                continue

            (start_x, start_y), (end_x, end_y), vertical = paths[car["approach"]]
            x = start_x + (end_x - start_x) * progress
            y = start_y + (end_y - start_y) * progress
            self.draw_car(x, y, colors[car["approach"]], vertical)
            still_moving.append(car)

        self.moving_cars = still_moving

    def draw(self, current_time):
        self.canvas.delete("all")
        self.canvas.create_text(
            410,
            28,
            text="Four-Way Intersection",
            font=("Arial", 20, "bold"),
            fill="#111827",
        )
        self.draw_road()

        signal_name, phase = self.signal_for_second(self.current_second)
        self.draw_signals(phase)
        self.draw_queues()
        self.draw_moving_cars(current_time)

        displayed_second = min(self.current_second + (1 if self.start_time else 0), self.run_seconds)
        self.canvas.create_text(
            410,
            523,
            text=f"Second {displayed_second} / {self.run_seconds}  ·  {signal_name}  ·  Arrived: {self.arrived}  ·  Served: {self.served}",
            font=("Arial", 13, "bold"),
            fill="#111827",
        )

        average_wait = self.total_wait / self.served if self.served else 0.0
        queue_text = "    ".join(
            f"{approach}: {len(self.queues[approach])}"
            for approach in APPROACHES
        )
        self.canvas.create_text(
            410,
            551,
            text=f"Queues  {queue_text}  ·  Peak: {self.peak_queue}  ·  Avg. wait: {average_wait:.1f}s",
            font=("Arial", 10),
            fill="#374151",
        )


def main():
    parser = argparse.ArgumentParser(
        description="View a traffic intersection simulation."
    )
    parser.add_argument("trace", nargs="?")
    parser.add_argument("--scenario", choices=SCENARIOS, default="north-south-heavy")
    parser.add_argument("--seed", type=int, default=5100)
    parser.add_argument("--seconds", type=int, default=120)
    parser.add_argument("--green", type=int, default=4)
    args = parser.parse_args()

    if args.seconds < 1 or args.green < 1:
        parser.error("Run duration and green duration must be positive.")

    if args.trace:
        try:
            arrivals = read_arrivals(Path(args.trace), args.seconds)
        except (OSError, ValueError) as error:
            parser.error(str(error))
    else:
        arrivals = {}
        for second, approach in generate_arrivals(
            args.scenario, args.seconds, args.seed
        ):
            arrivals.setdefault(second, []).append(approach)

    root = tk.Tk()
    IntersectionView(root, arrivals, args.seconds, args.green)
    root.mainloop()


if __name__ == "__main__":
    main()
