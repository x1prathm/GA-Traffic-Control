import argparse
import math
import sys
import time
import tkinter as tk
from tkinter import messagebox, ttk
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from controller.adaptive import (
    DEFAULT_MAX_GREEN_SECONDS,
    choose_next_phase,
)  # noqa: I001
from simulation.arrivals import SCENARIOS, generate_arrivals
from simulation.intersection import (
    APPROACHES,
    LANES_PER_APPROACH,
    ROUTES,
    read_arrivals,
)

GA_QUEUE_WEIGHT = 0.70
GA_WAIT_WEIGHT = 0.30


class IntersectionView:
    BACKGROUND = "#f3f4f6"
    SURFACE = "#ffffff"
    TEXT = "#111827"
    MUTED = "#4b5563"
    BLUE = "#2563eb"
    MAP_SCALE = 0.9

    def __init__(self, root, arrivals, run_seconds, green_seconds, max_green_seconds):
        self.root = root
        self.arrivals = arrivals
        self.run_seconds = run_seconds
        self.green_seconds = green_seconds
        self.max_green_seconds = max_green_seconds
        self.yellow_seconds = 1
        self.all_red_seconds = 1
        self.cycle_seconds = 2 * (green_seconds + 2)
        self.queues = {approach: [] for approach in APPROACHES}
        self.count_inputs = {}
        self.count_spinboxes = {}
        self.add_buttons = {}
        self.moving_cars = []
        self.next_second = 0
        self.current_second = 0
        self.current_phase = "NS"
        self.signal_state = "green"
        self.green_elapsed = 0
        self.transition_elapsed = 0
        self.next_phase = None
        self.signal_name = "North-South green"
        self.served = 0
        self.arrived = 0
        self.total_wait = 0
        self.max_wait = 0
        self.peak_queue = 0
        self.start_time = None
        self.animation_job = None
        self._map_geometry = (450, 280, self.MAP_SCALE)
        self._signal_style_colors = None

        self.root.title("GA Traffic Control — Intersection Simulation")
        self.root.configure(bg=self.BACKGROUND)
        self.root.resizable(True, True)

        style = ttk.Style(root)
        self.style = style
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("App.TFrame", background=self.BACKGROUND)
        style.configure("Surface.TFrame", background=self.SURFACE)
        style.configure(
            "App.TLabel", background=self.BACKGROUND, foreground=self.TEXT
        )
        style.configure(
            "Surface.TLabel", background=self.SURFACE, foreground=self.TEXT
        )
        style.configure(
            "Muted.Surface.TLabel", background=self.SURFACE, foreground=self.MUTED
        )
        style.configure(
            "Signal.TLabel",
            background="#dcfce7",
            foreground="#166534",
            padding=(10, 6),
            font=("Arial", 11, "bold"),
        )
        style.configure("App.TButton", padding=(12, 7), font=("Arial", 10, "bold"))
        style.configure(
            "Primary.TButton",
            padding=(16, 8),
            background=self.BLUE,
            foreground="#ffffff",
            font=("Arial", 10, "bold"),
        )
        style.map(
            "Primary.TButton",
            background=[("disabled", "#9ca3af"), ("active", "#1d4ed8")],
            foreground=[("disabled", "#f9fafb")],
        )

        layout = ttk.Frame(root, style="App.TFrame", padding=(24, 18))
        layout.pack(fill=tk.BOTH, expand=True)

        heading = ttk.Frame(layout, style="App.TFrame")
        heading.pack(fill=tk.X, pady=(0, 14))
        ttk.Label(
            heading,
            text="Four-Way Intersection",
            style="App.TLabel",
            font=("Arial", 22, "bold"),
        ).pack(anchor=tk.W)
        ttk.Label(
            heading,
            text="Set starting traffic, then use +1 to add vehicles while the adaptive signals run.",
            style="App.TLabel",
            font=("Arial", 10),
        ).pack(anchor=tk.W, pady=(3, 0))

        input_panel = ttk.Frame(layout, style="Surface.TFrame", padding=(16, 12))
        input_panel.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(
            input_panel,
            text="Starting vehicles",
            style="Surface.TLabel",
            font=("Arial", 10, "bold"),
        ).pack(side=tk.LEFT, padx=(0, 12))

        for approach in APPROACHES:
            group = ttk.Frame(input_panel, style="Surface.TFrame")
            group.pack(side=tk.LEFT, padx=5)
            ttk.Label(
                group,
                text=approach,
                style="Surface.TLabel",
                font=("Arial", 10, "bold"),
            ).pack(
                side=tk.LEFT, padx=3
            )
            count = tk.StringVar(value="0")
            self.count_inputs[approach] = count
            count_spinbox = ttk.Spinbox(
                group, from_=0, to=100, width=4, textvariable=count
            )
            count_spinbox.pack(side=tk.LEFT)
            self.count_spinboxes[approach] = count_spinbox
            add_button = ttk.Button(
                group,
                text="+1",
                style="App.TButton",
                command=lambda direction=approach: self.add_vehicle(direction),
                state=tk.DISABLED,
            )
            add_button.pack(side=tk.LEFT, padx=(4, 0))
            self.add_buttons[approach] = add_button

        duration_group = ttk.Frame(input_panel, style="Surface.TFrame")
        duration_group.pack(side=tk.RIGHT, padx=(12, 0))
        ttk.Label(
            duration_group,
            text="Duration (seconds)",
            style="Surface.TLabel",
        ).pack(side=tk.LEFT, padx=3)
        self.duration_input = tk.StringVar(value=str(run_seconds))
        self.duration_spinbox = ttk.Spinbox(
            duration_group,
            from_=1,
            to=3600,
            width=6,
            textvariable=self.duration_input,
        )
        self.duration_spinbox.pack(side=tk.LEFT)

        self.canvas = tk.Canvas(
            layout,
            width=900,
            height=480,
            bg=self.BACKGROUND,
            highlightthickness=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        dashboard = ttk.Frame(layout, style="Surface.TFrame", padding=(16, 12))
        dashboard.pack(fill=tk.X)
        status_row = ttk.Frame(dashboard, style="Surface.TFrame")
        status_row.pack(fill=tk.X)
        self.status_label = ttk.Label(
            status_row,
            text="Second 0 / 120  ·  North-South green",
            style="Surface.TLabel",
            font=("Arial", 12, "bold"),
        )
        self.status_label.pack(side=tk.LEFT)
        self.progress = ttk.Progressbar(
            status_row, maximum=100, mode="determinate", length=180
        )
        self.progress.pack(side=tk.RIGHT, padx=(12, 0))

        self.metric_label = ttk.Label(
            dashboard,
            text="Arrived 0  ·  Served 0  ·  Peak queue 0  ·  Average wait 0.0s",
            style="Muted.Surface.TLabel",
            font=("Arial", 10),
        )
        self.metric_label.pack(anchor=tk.W, pady=(7, 0))
        self.queue_label = ttk.Label(
            dashboard,
            text="Queues   N 0     S 0     E 0     W 0",
            style="Muted.Surface.TLabel",
            font=("Arial", 10),
        )
        self.queue_label.pack(anchor=tk.W, pady=(4, 0))
        self.timing_label = ttk.Label(
            dashboard,
            text="Signal timing   Green 0s · min 4s · max 15s · Yellow 1s · All-red 1s",
            style="Muted.Surface.TLabel",
            font=("Arial", 9),
        )
        self.timing_label.pack(anchor=tk.W, pady=(4, 0))

        controls = ttk.Frame(layout, style="App.TFrame")
        controls.pack(fill=tk.X, pady=(12, 0))
        self.start_button = ttk.Button(
            controls,
            text="Start simulation",
            style="Primary.TButton",
            command=self.start,
        )
        self.start_button.pack(side=tk.LEFT, padx=(0, 8))
        self.reset_button = ttk.Button(
            controls,
            text="Reset",
            style="App.TButton",
            command=self.reset,
        )
        self.reset_button.pack(side=tk.LEFT)
        ttk.Label(
            controls,
            text=f"GA weights · queue {GA_QUEUE_WEIGHT:.2f} · wait {GA_WAIT_WEIGHT:.2f}",
            style="App.TLabel",
        ).pack(side=tk.RIGHT)

        self.root.minsize(900, 850)
        self.canvas.bind("<Configure>", self.on_canvas_resize)
        self.draw(time.monotonic())

    def current_signal(self):
        if self.signal_state == "yellow":
            name = "North-South" if self.current_phase == "NS" else "East-West"
            return f"{name} yellow", f"{self.current_phase}-yellow"
        if self.signal_state == "all-red":
            return "All-red", "all-red"
        name = "North-South" if self.current_phase == "NS" else "East-West"
        return f"{name} green", self.current_phase

    def add_vehicle(self, approach):
        if self.start_time is None:
            return

        self.queues[approach].append(self.current_second)
        self.arrived += 1
        self.peak_queue = max(
            self.peak_queue,
            sum(len(queue) for queue in self.queues.values()),
        )
        self.draw(time.monotonic())

    def start(self):
        if self.start_time is not None or self.next_second > 0:
            return

        try:
            starting_counts = {
                approach: int(self.count_inputs[approach].get())
                for approach in APPROACHES
            }
            run_seconds = int(self.duration_input.get())
        except ValueError:
            messagebox.showerror(
                "Invalid input",
                "Enter whole numbers for the vehicle counts and run duration.",
            )
            return

        if any(count < 0 for count in starting_counts.values()):
            messagebox.showerror("Invalid count", "Vehicle counts cannot be negative.")
            return
        if run_seconds < 1:
            messagebox.showerror(
                "Invalid duration", "Run duration must be at least 1 second."
            )
            return

        self.run_seconds = run_seconds
        self.start_time = time.monotonic()

        for approach, count in starting_counts.items():
            self.queues[approach] = [0] * count
        self.arrived = sum(starting_counts.values())
        self.peak_queue = self.arrived
        self.start_button.configure(state=tk.DISABLED)
        self.duration_spinbox.configure(state=tk.DISABLED)
        for spinbox in self.count_spinboxes.values():
            spinbox.configure(state=tk.DISABLED)
        for button in self.add_buttons.values():
            button.configure(state=tk.NORMAL)
        self.animate()

    def reset(self):
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)

        self.queues = {approach: [] for approach in APPROACHES}
        self.moving_cars = []
        self.next_second = 0
        self.current_second = 0
        self.current_phase = "NS"
        self.signal_state = "green"
        self.green_elapsed = 0
        self.transition_elapsed = 0
        self.next_phase = None
        self.signal_name = "North-South green"
        self.served = 0
        self.arrived = 0
        self.total_wait = 0
        self.max_wait = 0
        self.peak_queue = 0
        self.start_time = None
        self.animation_job = None
        self.start_button.configure(state=tk.NORMAL, text="Start simulation")
        self.duration_spinbox.configure(state=tk.NORMAL)
        for spinbox in self.count_spinboxes.values():
            spinbox.configure(state=tk.NORMAL)
        for button in self.add_buttons.values():
            button.configure(state=tk.DISABLED)
        self.draw(time.monotonic())

    def process_second(self, second, current_time):
        for approach in self.arrivals.get(second, []):
            self.queues[approach].append(second)
            self.arrived += 1

        if self.signal_state == "green":
            requested_phase = choose_next_phase(
                self.queues,
                second,
                self.current_phase,
                self.green_elapsed,
                self.green_seconds,
                self.max_green_seconds,
                GA_QUEUE_WEIGHT,
                GA_WAIT_WEIGHT,
            )
            if requested_phase != self.current_phase:
                self.next_phase = requested_phase
                self.signal_state = "yellow"
                self.transition_elapsed = 0
                green_approaches = ()
            else:
                green_approaches = (
                    ("N", "S") if self.current_phase == "NS" else ("E", "W")
                )
                self.green_elapsed += 1
        elif self.signal_state == "yellow":
            green_approaches = ()
            self.transition_elapsed += 1
            if self.transition_elapsed >= self.yellow_seconds:
                self.signal_state = "all-red"
                self.transition_elapsed = 0
        else:
            green_approaches = ()
            self.transition_elapsed += 1
            if self.transition_elapsed >= self.all_red_seconds:
                self.current_phase = self.next_phase
                self.signal_state = "green"
                self.green_elapsed = 0
                self.transition_elapsed = 0

        self.signal_name, _ = self.current_signal()

        for approach in green_approaches:
            for lane in range(LANES_PER_APPROACH):
                if not self.queues[approach]:
                    break

                arrival_second = self.queues[approach].pop(0)
                self.served += 1
                vehicle_wait = second - arrival_second
                self.total_wait += vehicle_wait
                self.max_wait = max(self.max_wait, vehicle_wait)
                self.moving_cars.append(
                    {
                        "approach": approach,
                        "destination": ROUTES[approach],
                        "lane": lane,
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
            for button in self.add_buttons.values():
                button.configure(state=tk.DISABLED)
            self.animation_job = None
            return

        self.animation_job = self.root.after(33, self.animate)

    def map_point(self, x, y):
        center_x, center_y, scale = self._map_geometry
        angle = 0
        offset_x = x - 410
        offset_y = y - 282.5
        return (
            center_x
            + scale * (offset_x * math.cos(angle) - offset_y * math.sin(angle)),
            center_y
            + scale * (offset_x * math.sin(angle) + offset_y * math.cos(angle)),
        )

    def map_geometry(self, canvas_width, canvas_height):
        scale = max(
            0.1,
            min(
                self.MAP_SCALE,
                max(canvas_width - 60, 1) / 724,
                max(canvas_height - 30, 1) / 570,
            ),
        )
        return canvas_width / 2, canvas_height / 2, scale

    def draw_map_rectangle(self, x1, y1, x2, y2, **options):
        points = [
            self.map_point(x1, y1),
            self.map_point(x2, y1),
            self.map_point(x2, y2),
            self.map_point(x1, y2),
        ]
        flattened = [coordinate for point in points for coordinate in point]
        self.canvas.create_polygon(*flattened, **options)

    def draw_map_line(self, *coordinates, **options):
        points = [
            self.map_point(coordinates[index], coordinates[index + 1])
            for index in range(0, len(coordinates), 2)
        ]
        flattened = [coordinate for point in points for coordinate in point]
        self.canvas.create_line(*flattened, **options)

    def draw_map_text(self, x, y, **options):
        self.canvas.create_text(*self.map_point(x, y), **options)

    def draw_map_oval(self, x, y, radius, **options):
        mapped_x, mapped_y = self.map_point(x, y)
        _, _, scale = self._map_geometry
        mapped_radius = radius * scale * 0.85
        self.canvas.create_oval(
            mapped_x - mapped_radius,
            mapped_y - mapped_radius,
            mapped_x + mapped_radius,
            mapped_y + mapped_radius,
            **options,
        )

    def draw_signal(self, x, y, color, vertical=False):
        if vertical:
            bounds = (x - 4, y - 22, x + 4, y + 22)
        else:
            bounds = (x - 22, y - 4, x + 22, y + 4)
        self.draw_map_rectangle(
            *bounds,
            fill=color,
            outline="#111827",
            width=2,
        )

    def draw_car(self, x, y, color, vertical):
        if vertical:
            bounds = (x - 8, y - 16, x + 8, y + 16)
        else:
            bounds = (x - 16, y - 8, x + 16, y + 8)

        self.draw_map_rectangle(
            *bounds,
            fill=color,
            outline="#111827",
            width=1,
        )

    def draw_road(self):
        for bounds in (
            (70, 55, 250, 135),
            (570, 55, 750, 135),
            (70, 435, 250, 510),
            (570, 435, 750, 510),
        ):
            self.draw_map_rectangle(*bounds, fill="#b9e39f", outline="")

        self.draw_map_rectangle(258, -10, 562, 560, fill="#e7e4dc", outline="")
        self.draw_map_rectangle(48, 133, 772, 437, fill="#e7e4dc", outline="")
        self.draw_map_rectangle(270, 0, 550, 550, fill="#8b9094", outline="")
        self.draw_map_rectangle(60, 145, 760, 425, fill="#8b9094", outline="")
        for x, y in ((160, 95), (660, 95), (160, 470), (660, 470)):
            self.draw_map_oval(x, y, 18, fill="#a9d98d", outline="")

        self.draw_map_line(340, 0, 340, 110, fill="#f9fafb", width=2, dash=(10, 8))
        self.draw_map_line(480, 0, 480, 110, fill="#f9fafb", width=2, dash=(10, 8))
        self.draw_map_line(340, 460, 340, 550, fill="#f9fafb", width=2, dash=(10, 8))
        self.draw_map_line(480, 460, 480, 550, fill="#f9fafb", width=2, dash=(10, 8))
        self.draw_map_line(60, 215, 270, 215, fill="#f9fafb", width=2, dash=(10, 8))
        self.draw_map_line(550, 215, 760, 215, fill="#f9fafb", width=2, dash=(10, 8))
        self.draw_map_line(60, 355, 270, 355, fill="#f9fafb", width=2, dash=(10, 8))
        self.draw_map_line(550, 355, 760, 355, fill="#f9fafb", width=2, dash=(10, 8))

        self.draw_map_line(404, 0, 404, 110, fill="#eab308", width=3)
        self.draw_map_line(416, 0, 416, 110, fill="#eab308", width=3)
        self.draw_map_line(404, 460, 404, 550, fill="#eab308", width=3)
        self.draw_map_line(416, 460, 416, 550, fill="#eab308", width=3)
        self.draw_map_line(60, 279, 270, 279, fill="#eab308", width=3)
        self.draw_map_line(60, 291, 270, 291, fill="#eab308", width=3)
        self.draw_map_line(550, 279, 760, 279, fill="#eab308", width=3)
        self.draw_map_line(550, 291, 760, 291, fill="#eab308", width=3)

        self.draw_map_line(270, 145, 404, 145, fill="#f9fafb", width=3)
        self.draw_map_line(416, 425, 550, 425, fill="#f9fafb", width=3)
        self.draw_map_line(270, 291, 270, 425, fill="#f9fafb", width=3)
        self.draw_map_line(550, 145, 550, 279, fill="#f9fafb", width=3)

    def draw_signals(self, phase):
        north_south_color = (
            "#22c55e"
            if phase == "NS"
            else "#eab308"
            if phase == "NS-yellow"
            else "#ef4444"
        )
        east_west_color = (
            "#22c55e"
            if phase == "EW"
            else "#eab308"
            if phase == "EW-yellow"
            else "#ef4444"
        )

        signal_heads = (
            ((300, 470), (370, 470), north_south_color, False),
            ((450, 100), (520, 100), north_south_color, False),
            ((595, 320), (595, 390), east_west_color, True),
            ((225, 180), (225, 250), east_west_color, True),
        )
        for lane_a, lane_b, color, vertical in signal_heads:
            self.draw_signal(*lane_a, color, vertical)
            self.draw_signal(*lane_b, color, vertical)

    def draw_crosswalks(self):
        for x in range(270, 550, 12):
            self.draw_map_rectangle(x, 110, x + 7, 145, fill="#f9fafb", outline="")
            self.draw_map_rectangle(x, 425, x + 7, 460, fill="#f9fafb", outline="")
        for y in range(145, 425, 12):
            self.draw_map_rectangle(235, y, 270, y + 7, fill="#f9fafb", outline="")
            self.draw_map_rectangle(550, y, 585, y + 7, fill="#f9fafb", outline="")

    def draw_queues(self):
        positions = {
            "N": ((300, 90), (370, 90), True, 0, -30),
            "S": ((450, 478), (520, 478), True, 0, 30),
            "W": ((218, 320), (218, 390), False, -34, 0),
            "E": ((602, 180), (602, 250), False, 34, 0),
        }
        colors = {"N": "#60a5fa", "S": "#a78bfa", "E": "#f472b6", "W": "#fb923c"}

        for approach, queue in self.queues.items():
            lane_a, lane_b, vertical, step_x, step_y = positions[approach]
            for index in range(min(len(queue), 6)):
                lane = index % LANES_PER_APPROACH
                row = index // LANES_PER_APPROACH
                x, y = (lane_a, lane_b)[lane]
                self.draw_car(
                    x + step_x * row,
                    y + step_y * row,
                    colors[approach],
                    vertical,
                )

    def draw_moving_cars(self, current_time):
        paths = {
            "N": (((300, 110), (300, 460)), ((370, 110), (370, 460)), True),
            "S": (((450, 460), (450, 110)), ((520, 460), (520, 110)), True),
            "W": (((235, 320), (585, 320)), ((235, 390), (585, 390)), False),
            "E": (((585, 180), (235, 180)), ((585, 250), (235, 250)), False),
        }
        colors = {"N": "#60a5fa", "S": "#a78bfa", "E": "#f472b6", "W": "#fb923c"}
        still_moving = []

        for car in self.moving_cars:
            progress = (current_time - car["start_time"]) / 0.85
            if progress >= 1:
                continue

            path_a, path_b, vertical = paths[car["approach"]]
            (start_x, start_y), (end_x, end_y) = (path_a, path_b)[car["lane"]]
            x = start_x + (end_x - start_x) * progress
            y = start_y + (end_y - start_y) * progress
            self.draw_car(x, y, colors[car["approach"]], vertical)
            still_moving.append(car)

        self.moving_cars = still_moving

    def draw(self, current_time):
        self.canvas.delete("all")
        self.draw_road()

        signal_name, phase = self.current_signal()
        self.draw_crosswalks()
        self.draw_signals(phase)
        self.draw_queues()
        self.draw_moving_cars(current_time)

        displayed_second = min(
            self.current_second + (1 if self.start_time else 0), self.run_seconds
        )
        average_wait = self.total_wait / self.served if self.served else 0.0
        queued_max_wait = max(
            (
                displayed_second - arrival_second
                for queue in self.queues.values()
                for arrival_second in queue
            ),
            default=0,
        )
        longest_wait = max(self.max_wait, queued_max_wait)
        self.status_label.configure(
            text=f"Second {displayed_second} / {self.run_seconds}  ·  {signal_name}",
            style="Signal.TLabel",
        )
        signal_colors = (
            ("#dcfce7", "#166534")
            if "green" in signal_name
            else ("#fef3c7", "#92400e")
            if "yellow" in signal_name
            else ("#fee2e2", "#991b1b")
        )
        if signal_colors != self._signal_style_colors:
            self.style.configure(
                "Signal.TLabel",
                background=signal_colors[0],
                foreground=signal_colors[1],
                padding=(10, 6),
                font=("Arial", 11, "bold"),
            )
            self._signal_style_colors = signal_colors
        self.metric_label.configure(
            text=f"Arrived {self.arrived}  ·  Served {self.served}  ·  Peak queue {self.peak_queue}  ·  Avg. wait {average_wait:.1f}s  ·  Longest wait {longest_wait}s"
        )
        queue_text = "     ".join(
            f"{approach} {len(self.queues[approach])}" for approach in APPROACHES
        )
        self.queue_label.configure(text=f"Queues   {queue_text}")
        if self.signal_state == "green":
            timing_text = (
                f"Green elapsed {self.green_elapsed}s  ·  "
                f"minimum {self.green_seconds}s  ·  "
                f"maximum {self.max_green_seconds}s"
            )
        elif self.signal_state == "yellow":
            timing_text = f"Yellow transition  ·  {self.yellow_seconds}s"
        else:
            timing_text = f"All-red transition  ·  {self.all_red_seconds}s"
        self.timing_label.configure(text=f"Signal timing   {timing_text}")
        self.progress.configure(
            value=(100 * displayed_second / self.run_seconds)
            if self.run_seconds
            else 0
        )

    def on_canvas_resize(self, _event):
        self._map_geometry = self.map_geometry(_event.width, _event.height)
        self.draw(time.monotonic())


def main():
    parser = argparse.ArgumentParser(
        description="View a traffic intersection simulation."
    )
    parser.add_argument("trace", nargs="?")
    parser.add_argument("--scenario", choices=SCENARIOS)
    parser.add_argument("--seed", type=int, default=5100)
    parser.add_argument("--seconds", type=int, default=120)
    parser.add_argument("--green", type=int, default=4)
    parser.add_argument("--max-green", type=int)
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

    if args.trace:
        try:
            arrivals = read_arrivals(Path(args.trace), args.seconds)
        except (OSError, ValueError) as error:
            parser.error(str(error))
    elif args.scenario:
        arrivals = {}
        for second, approach in generate_arrivals(
            args.scenario, args.seconds, args.seed
        ):
            arrivals.setdefault(second, []).append(approach)
    else:
        arrivals = {}

    root = tk.Tk()
    IntersectionView(root, arrivals, args.seconds, args.green, max_green_seconds)
    root.mainloop()


if __name__ == "__main__":
    main()
