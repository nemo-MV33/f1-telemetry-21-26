"""The Sessions tab: browse laps recorded by `recorder.SessionRecorder`,
replay the full telemetry chart grid for one lap, and export it to CSV.
Deliberately simpler than Northly F1's Sessions screen (no driver
comparison, no dominance maps) - this is the desktop companion's read-back
of its own local recordings, not a port of the whole iOS feature set.
"""

from __future__ import annotations

import csv
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .recorder import SESSIONS_DIR, list_laps, list_sessions, load_json
from .telemetry_tab import TelemetryTab

FG = "#e8e9ec"


class SessionsView(ttk.Frame):
    def __init__(self, master, sessions_dir: Path = SESSIONS_DIR):
        super().__init__(master, style="TFrame")
        self.sessions_dir = sessions_dir
        self._sessions: list = []
        self._laps: list = []
        self._current_lap_data: dict | None = None
        self._build()
        self.refresh()

    def _build(self):
        self.columnconfigure(0, weight=0, minsize=240)
        self.columnconfigure(1, weight=0, minsize=160)
        self.columnconfigure(2, weight=1)
        self.rowconfigure(0, weight=1)

        left = ttk.Frame(self, style="Panel.TFrame", padding=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(10, 8), pady=10)
        ttk.Label(left, text="Sessions", style="Panel.TLabel", font=("SF Pro Display", 13, "bold")).pack(anchor="w")
        ttk.Button(left, text="Refresh", command=self.refresh).pack(anchor="w", pady=(6, 6))
        self.sessions_list = tk.Listbox(left, bg="#11131a", fg=FG, borderwidth=0, highlightthickness=0, selectbackground="#3ea6ff")
        self.sessions_list.pack(fill="both", expand=True)
        self.sessions_list.bind("<<ListboxSelect>>", self._on_session_selected)

        mid = ttk.Frame(self, style="Panel.TFrame", padding=10)
        mid.grid(row=0, column=1, sticky="nsew", padx=(0, 8), pady=10)
        ttk.Label(mid, text="Laps", style="Panel.TLabel", font=("SF Pro Display", 13, "bold")).pack(anchor="w")
        self.laps_list = tk.Listbox(mid, bg="#11131a", fg=FG, borderwidth=0, highlightthickness=0, selectbackground="#3ea6ff")
        self.laps_list.pack(fill="both", expand=True, pady=(6, 6))
        self.laps_list.bind("<<ListboxSelect>>", self._on_lap_selected)
        ttk.Button(mid, text="Export CSV...", command=self._export_csv).pack(fill="x")

        right = ttk.Frame(self, style="TFrame")
        right.grid(row=0, column=2, sticky="nsew", padx=(0, 10), pady=10)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)
        self.lap_title_var = tk.StringVar(value="Pick a lap on the left")
        ttk.Label(right, textvariable=self.lap_title_var, style="Header.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.lap_charts = TelemetryTab(right)
        self.lap_charts.grid(row=1, column=0, sticky="nsew")

    def refresh(self):
        self._sessions = list_sessions(self.sessions_dir)
        self.sessions_list.delete(0, "end")
        for s in self._sessions:
            meta_path = s / "meta.json"
            label = s.name
            if meta_path.exists():
                meta = load_json(meta_path)
                label = f"{meta.get('track_name', s.name)} - {meta.get('started_at', '')}"
            self.sessions_list.insert("end", label)
        if not self._sessions:
            self.sessions_list.insert("end", "(no recordings yet - drive a lap)")

    def _on_session_selected(self, _event):
        sel = self.sessions_list.curselection()
        if not sel or not self._sessions:
            return
        session_dir = self._sessions[sel[0]]
        self._laps = list_laps(session_dir)
        self.laps_list.delete(0, "end")
        for lap_path in self._laps:
            data = load_json(lap_path)
            t = data.get("lap_time", 0)
            minutes = int(t // 60)
            secs = t - minutes * 60
            self.laps_list.insert("end", f"Lap {data.get('lap_number', '?')} - {minutes}:{secs:06.3f}")
        if not self._laps:
            self.laps_list.insert("end", "(no completed laps in this session)")

    def _on_lap_selected(self, _event):
        sel = self.laps_list.curselection()
        if not sel or not self._laps:
            return
        data = load_json(self._laps[sel[0]])
        self._current_lap_data = data
        self.lap_title_var.set(f"Lap {data.get('lap_number', '?')} - {data.get('lap_time', 0):.3f}s")
        self.lap_charts.load_lap(data.get("samples", []))

    def _export_csv(self):
        if not self._current_lap_data:
            messagebox.showinfo("Export CSV", "Pick a lap first.")
            return
        samples = self._current_lap_data.get("samples", [])
        if not samples:
            messagebox.showinfo("Export CSV", "This lap has no recorded samples.")
            return
        lap_num = self._current_lap_data.get("lap_number", "lap")
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=f"lap_{lap_num}.csv",
            filetypes=[("CSV", "*.csv")],
        )
        if not path:
            return
        columns = sorted({key for sample in samples for key in sample.keys()})
        with open(path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            writer.writerows(samples)
        messagebox.showinfo("Export CSV", f"Saved {len(samples)} samples to {path}")
