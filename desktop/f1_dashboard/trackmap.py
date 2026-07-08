"""Live track map - drawn entirely from the player's own motion telemetry
as the session goes, not from a static image. No track artwork needed: the
car's own path traced lap after lap draws the circuit itself, the same way
a GPS watch draws a running route with no map tile underneath it.
"""

from __future__ import annotations

import tkinter as tk


class TrackMapCanvas(tk.Canvas):
    def __init__(self, master, **kwargs):
        kwargs.setdefault("bg", "#111318")
        kwargs.setdefault("highlightthickness", 0)
        super().__init__(master, **kwargs)
        self._points: list[tuple[float, float]] = []
        self._min_x = self._max_x = self._min_z = self._max_z = None

    def reset(self):
        self._points.clear()
        self._min_x = self._max_x = self._min_z = self._max_z = None
        self.delete("all")

    def add_point(self, x: float, z: float):
        if x == 0 and z == 0:
            return
        self._points.append((x, z))
        if self._min_x is None:
            self._min_x = self._max_x = x
            self._min_z = self._max_z = z
        else:
            self._min_x = min(self._min_x, x)
            self._max_x = max(self._max_x, x)
            self._min_z = min(self._min_z, z)
            self._max_z = max(self._max_z, z)
        # Redrawing the whole trail every point is fine at this point count
        # (a lap is a few thousand points at most) and keeps this simple -
        # no incremental-canvas-item bookkeeping to get wrong.
        self._redraw()

    def _redraw(self):
        self.delete("all")
        if len(self._points) < 2 or self._min_x is None:
            return
        width = max(self.winfo_width(), 1)
        height = max(self.winfo_height(), 1)
        pad = 24
        span_x = max(self._max_x - self._min_x, 1)
        span_z = max(self._max_z - self._min_z, 1)
        scale = min((width - pad * 2) / span_x, (height - pad * 2) / span_z)

        def project(x, z):
            px = pad + (x - self._min_x) * scale
            py = pad + (z - self._min_z) * scale
            return px, py

        coords = []
        for x, z in self._points:
            coords.extend(project(x, z))
        self.create_line(*coords, fill="#3ea6ff", width=3, joinstyle="round", capstyle="round")

        last_x, last_z = self._points[-1]
        px, py = project(last_x, last_z)
        r = 5
        self.create_oval(px - r, py - r, px + r, py + r, fill="#ff3b30", outline="")
