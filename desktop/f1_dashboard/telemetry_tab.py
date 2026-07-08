"""The "Telemetry" tab - the full grid of per-lap charts, the desktop
equivalent of Northly F1's lap telemetry cards (speed/RPM/pedals/steering/
gear/tyre & brake temps/pressures/g-force/ERS). Lives in a scrollable canvas
since 13 charts don't fit one screen at a readable size.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .chart import LineChart, MultiLineChart

PANEL = "#1e2129"
FG = "#e8e9ec"
MUTED = "#8a8f9c"
ACCENT = "#3ea6ff"
GOOD = "#33d17a"
BAD = "#ff5c5c"
BG = "#15171c"

WHEEL_COLORS = [
    ("rear_left", "#3ea6ff"), ("rear_right", "#ffb833"),
    ("front_left", "#33d17a"), ("front_right", "#ff5c5c"),
]


class TelemetryTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, style="TFrame")
        self._charts: dict[str, object] = {}
        self._build()

    def _build(self):
        canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        grid = ttk.Frame(canvas, style="TFrame", padding=16)
        window_id = canvas.create_window((0, 0), window=grid, anchor="nw")
        grid.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(window_id, width=e.width))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-e.delta / 2), "units"))

        specs = [
            ("speed", "Speed (km/h)", lambda p: LineChart(p, color=ACCENT, y_min=0, y_max=360)),
            ("rpm", "Engine RPM", lambda p: LineChart(p, color="#ff9f0a", y_min=0, y_max=15000)),
            ("throttle", "Throttle", lambda p: LineChart(p, color=GOOD, y_min=0, y_max=1, fill=True)),
            ("brake", "Brake", lambda p: LineChart(p, color=BAD, y_min=0, y_max=1, fill=True)),
            ("steer", "Steering", lambda p: LineChart(p, color="#c77dff", y_min=-1, y_max=1)),
            ("gear", "Gear", lambda p: LineChart(p, color="#8a8f9c", y_min=-1, y_max=8)),
            ("tyre_surface", "Tyre surface temp (°C)", lambda p: MultiLineChart(p, series=[(f"tyre_surface_{k}", c) for k, c in WHEEL_COLORS], y_min=40, y_max=140)),
            ("tyre_inner", "Tyre inner temp (°C)", lambda p: MultiLineChart(p, series=[(f"tyre_inner_{k}", c) for k, c in WHEEL_COLORS], y_min=40, y_max=140)),
            ("brake_temp", "Brake temp (°C)", lambda p: MultiLineChart(p, series=[(f"brake_temp_{k}", c) for k, c in WHEEL_COLORS], y_min=100, y_max=1200)),
            ("tyre_pressure", "Tyre pressure (PSI)", lambda p: MultiLineChart(p, series=[(f"tyre_pressure_{k}", c) for k, c in WHEEL_COLORS], y_min=15, y_max=30)),
            ("engine_temp", "Engine temp (°C)", lambda p: LineChart(p, color="#ff453a", y_min=60, y_max=140)),
            ("gforce", "G-force", lambda p: MultiLineChart(p, series=[("gforce_lat", "#3ea6ff"), ("gforce_lon", "#ff5c5c")], y_min=-6, y_max=6)),
            ("ers", "ERS store (J)", lambda p: LineChart(p, color="#33d17a", y_min=0, y_max=4_000_000)),
        ]

        columns = 3
        for i in range(columns):
            grid.columnconfigure(i, weight=1)
        for index, (key, title, factory) in enumerate(specs):
            r, c = divmod(index, columns)
            cell = ttk.Frame(grid, style="Panel.TFrame", padding=10)
            cell.grid(row=r, column=c, sticky="nsew", padx=6, pady=6)
            ttk.Label(cell, text=title, style="Muted.TLabel").pack(anchor="w")
            chart = factory(cell)
            chart.configure(height=110)
            chart.pack(fill="x", pady=(4, 0))
            self._charts[key] = chart

    def update_sample(self, sample: dict):
        for key, chart in self._charts.items():
            if isinstance(chart, MultiLineChart):
                chart.push(sample)
            else:
                chart.push(sample.get(key, 0))

    def reset(self):
        for chart in self._charts.values():
            chart.clear()

    def load_lap(self, samples: list):
        for key, chart in self._charts.items():
            if isinstance(chart, MultiLineChart):
                chart.load(samples)
            else:
                chart.load([s.get(key, 0) for s in samples])
