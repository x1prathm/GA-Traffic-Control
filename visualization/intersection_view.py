import argparse
import tkinter as tk
from pathlib import Path

from simulation.intersection import APPROACHES, ROUTES, read_arrivals


class IntersectionView:
    def __init__(self, root, arrivals, run_seconds, green_seconds):
        self.root = root
        self.arrivals = arrivals
        self.run_seconds = run_seconds
        self.green_seconds = green_seconds
        self.yellow_seconds = 1
        self.all_red_seconds = 1
        self.cycle_seconds = 2 * (
            green_seconds + self.yellow_seconds + self.all_red_seconds
        )
        self.second = 0
        self.queues = {approach: [] for approach in APPROACHES}
        self.served = 0
        self.total_wait = 0
        self.released_this_second = []
        self.running = False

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

        self.draw()

    def signal_for_second(self):
        position = self.second % self.cycle_seconds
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
        if self.running or self.second >= self.run_seconds:
            return
        self.running = True
        self.start_button.configure(state=tk.DISABLED)
        self.advance()

    def reset(self):
        self.running = False
        self.second = 0
        self.queues = {approach: [] for approach in APPROACHES}
        self.served = 0
        self.total_wait = 0
        self.released_this_second = []
        self.start_button.configure(state=tk.NORMAL, text="Start")
        self.draw()

    def advance(self):
        if self.second >= self.run_seconds:
            self.running = False
            self.start_button.configure(state=tk.NORMAL, text="Finished")
            return

        for approach in self.arrivals.get(self.second, []):
            self.queues[approach].append(self.second)

        _, phase = self.signal_for_second()
        self.released_this_second = []
        green_approaches = {
            "NS": ("N", "S"),
            "EW": ("E", "W"),
        }.get(phase, ())

        for approach in green_approaches:
            if self.queues[approach]:
                arrival_second = self.queues[approach].pop(0)
                self.served += 1
                self.total_wait += self.second - arrival_second
                self.released_this_second.append(
                    f"{approach} to {ROUTES[approach]}"
                )

        self.second += 1
        self.draw()
        self.root.after(250, self.advance)

    def draw_signal(self, x, y, color):
        self.canvas.create_oval(
            x - 12, y - 12, x + 12, y + 12,
            fill=color, outline="#111827", width=2
        )

    def draw_car(self, x, y, color):
        self.canvas.create_rectangle(
            x - 15, y - 8, x + 15, y + 8,
            fill=color, outline="#111827", width=1
        )

    def draw(self):
        self.canvas.delete("all")
        self.canvas.create_text(
            410, 28, text="Four-Way Intersection",
            font=("Arial", 20, "bold"), fill="#111827"
        )

        self.canvas.create_rectangle(300, 65, 520, 505, fill="#374151", outline="")
        self.canvas.create_rectangle(100, 175, 720, 395, fill="#374151", outline="")

        for y in range(80, 490, 35):
            self.canvas.create_line(409, y, 409, y + 18, fill="#f9fafb", width=3)
        for x in range(115, 705, 35):
            self.canvas.create_line(x, 284, x + 18, 284, fill="#f9fafb", width=3)

        self.canvas.create_line(300, 165, 350, 165, fill="#f9fafb", width=3)
        self.canvas.create_line(470, 165, 520, 165, fill="#f9fafb", width=3)
        self.canvas.create_line(300, 405, 350, 405, fill="#f9fafb", width=3)
        self.canvas.create_line(470, 405, 520, 405, fill="#f9fafb", width=3)
        self.canvas.create_line(290, 175, 290, 225, fill="#f9fafb", width=3)
        self.canvas.create_line(530, 175, 530, 225, fill="#f9fafb", width=3)
        self.canvas.create_line(290, 345, 290, 395, fill="#f9fafb", width=3)
        self.canvas.create_line(530, 345, 530, 395, fill="#f9fafb", width=3)

        signal_name, phase = self.signal_for_second()
        green_ns = phase == "NS"
        green_ew = phase == "EW"
        yellow_ns = phase == "NS-yellow"
        yellow_ew = phase == "EW-yellow"
        self.draw_signal(390, 235, "#22c55e" if green_ns else "#eab308" if yellow_ns else "#ef4444")
        self.draw_signal(430, 335, "#22c55e" if green_ns else "#eab308" if yellow_ns else "#ef4444")
        self.draw_signal(350, 305, "#22c55e" if green_ew else "#eab308" if yellow_ew else "#ef4444")
        self.draw_signal(470, 265, "#22c55e" if green_ew else "#eab308" if yellow_ew else "#ef4444")

        self.canvas.create_text(410, 75, text="N", font=("Arial", 15, "bold"), fill="white")
        self.canvas.create_text(410, 495, text="S", font=("Arial", 15, "bold"), fill="white")
        self.canvas.create_text(110, 285, text="W", font=("Arial", 15, "bold"), fill="white")
        self.canvas.create_text(710, 285, text="E", font=("Arial", 15, "bold"), fill="white")

        for index in range(min(len(self.queues["N"]), 8)):
            self.draw_car(385, 145 - index * 20, "#60a5fa")
        for index in range(min(len(self.queues["S"]), 8)):
            self.draw_car(435, 425 + index * 20, "#a78bfa")
        for index in range(min(len(self.queues["W"]), 8)):
            self.draw_car(250 - index * 34, 255, "#fb923c")
        for index in range(min(len(self.queues["E"]), 8)):
            self.draw_car(570 + index * 34, 315, "#f472b6")

        self.canvas.create_text(
            410, 520,
            text=f"Second {min(self.second, self.run_seconds)} / {self.run_seconds}    •    {signal_name}    •    Served: {self.served}",
            font=("Arial", 13, "bold"), fill="#111827"
        )

        released = ", ".join(self.released_this_second) or "None"
        self.canvas.create_text(
            410, 541, text=f"Released this second: {released}",
            font=("Arial", 10), fill="#374151"
        )

        queue_text = "    ".join(
            f"{approach}: {len(self.queues[approach])}"
            for approach in APPROACHES
        )
        self.canvas.create_text(
            410, 559, text=queue_text,
            font=("Arial", 10), fill="#374151"
        )


def main():
    parser = argparse.ArgumentParser(description="View a traffic intersection simulation.")
    parser.add_argument("trace", nargs="?", default="data/example_arrivals.csv")
    parser.add_argument("--seconds", type=int, default=24)
    parser.add_argument("--green", type=int, default=4)
    args = parser.parse_args()

    if args.seconds < 1 or args.green < 1:
        parser.error("Run duration and green duration must be positive.")

    try:
        arrivals = read_arrivals(Path(args.trace), args.seconds)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    root = tk.Tk()
    IntersectionView(root, arrivals, args.seconds, args.green)
    root.mainloop()


if __name__ == "__main__":
    main()
