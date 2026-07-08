"""Plain tkinter Canvas line charts - no matplotlib. Matplotlib alone would
roughly triple the size of the built executable and drag in numpy as a
dependency, for something a few dozen lines of Canvas drawing does just
fine at this data scale (one lap's worth of samples, not a scientific
plot).
"""

from __future__ import annotations

import tkinter as tk
from collections import deque


class LineChart(tk.Canvas):
    """Single-series chart - speed, throttle, brake, that kind of thing."""

    def __init__(self, master, *, color="#3ea6ff", max_points=600, y_min=0, y_max=100, fill=False, **kwargs):
        kwargs.setdefault("bg", "#111318")
        kwargs.setdefault("highlightthickness", 0)
        super().__init__(master, **kwargs)
        self.color = color
        self.fill = fill
        self.y_min = y_min
        self.y_max = y_max
        self._values: deque = deque(maxlen=max_points)
        self.bind("<Configure>", lambda e: self._redraw())

    def clear(self):
        self._values.clear()
        self.delete("all")

    def push(self, value: float):
        self._values.append(value)
        self._redraw()

    def load(self, values: list):
        self._values.clear()
        self._values.extend(values)
        self._redraw()

    def _redraw(self):
        self.delete("all")
        width = max(self.winfo_width(), 1)
        height = max(self.winfo_height(), 1)
        if len(self._values) < 2:
            return
        span = max(self.y_max - self.y_min, 1e-6)
        n = len(self._values)
        step = width / max(n - 1, 1)

        def y_of(v):
            v = min(max(v, self.y_min), self.y_max)
            return height - (v - self.y_min) / span * height

        coords = []
        for i, v in enumerate(self._values):
            coords.extend((i * step, y_of(v)))

        if self.fill:
            poly = [0, height] + coords + [width, height]
            self.create_polygon(*poly, fill=self.color, stipple="gray25", outline="")
        self.create_line(*coords, fill=self.color, width=2, joinstyle="round")


class MultiLineChart(tk.Canvas):
    """Several named series sharing one y-axis and time axis - the tyre
    wear/temperature-by-wheel charts, and lateral+longitudinal g-force,
    both need more than one line on the same plot.
    """

    def __init__(self, master, *, series: list, max_points=600, y_min=0, y_max=100, **kwargs):
        """`series` is a list of (name, color) pairs."""
        kwargs.setdefault("bg", "#111318")
        kwargs.setdefault("highlightthickness", 0)
        super().__init__(master, **kwargs)
        self.series = series
        self.y_min = y_min
        self.y_max = y_max
        self._values = {name: deque(maxlen=max_points) for name, _ in series}
        self.bind("<Configure>", lambda e: self._redraw())

    def clear(self):
        for dq in self._values.values():
            dq.clear()
        self.delete("all")

    def push(self, sample: dict):
        for name, _ in self.series:
            self._values[name].append(sample.get(name, 0))
        self._redraw()

    def load(self, samples: list):
        for dq in self._values.values():
            dq.clear()
        for sample in samples:
            for name, _ in self.series:
                self._values[name].append(sample.get(name, 0))
        self._redraw()

    def _redraw(self):
        self.delete("all")
        width = max(self.winfo_width(), 1)
        height = max(self.winfo_height(), 1)
        span = max(self.y_max - self.y_min, 1e-6)

        def y_of(v):
            v = min(max(v, self.y_min), self.y_max)
            return height - (v - self.y_min) / span * height

        for name, color in self.series:
            values = self._values[name]
            if len(values) < 2:
                continue
            step = width / max(len(values) - 1, 1)
            coords = []
            for i, v in enumerate(values):
                coords.extend((i * step, y_of(v)))
            self.create_line(*coords, fill=color, width=2, joinstyle="round")
