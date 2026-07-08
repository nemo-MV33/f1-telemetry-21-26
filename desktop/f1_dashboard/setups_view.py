"""The Setups tab: shows the car setup last received from the game
(`CarSetupData`), lets you type one in by hand too (every field is a plain
editable box, not a read-only label), and saves it locally tagged with your
team and the current track - the desktop equivalent of Northly F1's Setups
screen, minus the per-track recommendation library (that's real motorsport-
engineering content, out of scope for a byte-decoder side project).
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from .setups import SETUPS_DIR, list_setups, load_setup, save_setup

FG = "#e8e9ec"
MUTED = "#8a8f9c"

# (key, label, is_float) - the float ones are the four camber/toe values;
# everything else on a real setup screen is an integer slider.
FIELDS = [
    ("front_wing", "Front wing", False), ("rear_wing", "Rear wing", False),
    ("on_throttle_diff", "On-throttle diff", False), ("off_throttle_diff", "Off-throttle diff", False),
    ("front_camber", "Front camber", True), ("rear_camber", "Rear camber", True),
    ("front_toe", "Front toe", True), ("rear_toe", "Rear toe", True),
    ("front_suspension", "Front suspension", False), ("rear_suspension", "Rear suspension", False),
    ("front_arb", "Front anti-roll bar", False), ("rear_arb", "Rear anti-roll bar", False),
    ("front_ride_height", "Front ride height", False), ("rear_ride_height", "Rear ride height", False),
    ("brake_pressure", "Brake pressure", False), ("brake_bias", "Brake bias", False),
]

TYRE_FIELDS = [
    ("front_left", "Front left PSI"), ("front_right", "Front right PSI"),
    ("rear_left", "Rear left PSI"), ("rear_right", "Rear right PSI"),
]


class SetupsView(ttk.Frame):
    def __init__(self, master, settings, setups_dir: Path = SETUPS_DIR):
        super().__init__(master, style="TFrame")
        self.settings = settings
        self.setups_dir = setups_dir
        self.current_setup: dict | None = None
        self.current_track = ""
        self._build()
        self.refresh_saved()

    def _build(self):
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        left = ttk.Frame(self, style="Panel.TFrame", padding=14)
        left.grid(row=0, column=0, sticky="nsew", padx=(10, 8), pady=10)
        header = ttk.Frame(left, style="Panel.TFrame")
        header.pack(fill="x")
        ttk.Label(header, text="Setup", style="Panel.TLabel", font=("SF Pro Display", 13, "bold")).pack(side="left")
        ttk.Button(header, text="New (blank)", command=self._new_blank).pack(side="right")
        self.status_var = tk.StringVar(value="No setup received yet - open the setup screen in-game, or type one in by hand below.")
        ttk.Label(left, textvariable=self.status_var, style="Muted.TLabel", wraplength=340).pack(anchor="w", pady=(4, 10))

        grid = ttk.Frame(left, style="Panel.TFrame")
        grid.pack(fill="both", expand=True)
        grid.columnconfigure(1, weight=1)
        self.field_vars = {}
        r = 0
        for key, label, _is_float in FIELDS:
            ttk.Label(grid, text=label, style="Muted.TLabel").grid(row=r, column=0, sticky="w", pady=2)
            var = tk.StringVar(value="")
            ttk.Entry(grid, textvariable=var, width=10, justify="right").grid(row=r, column=1, sticky="e", pady=2)
            self.field_vars[key] = var
            r += 1
        ttk.Separator(grid).grid(row=r, column=0, columnspan=2, sticky="ew", pady=6)
        r += 1
        for key, label in TYRE_FIELDS:
            ttk.Label(grid, text=label, style="Muted.TLabel").grid(row=r, column=0, sticky="w", pady=2)
            var = tk.StringVar(value="")
            ttk.Entry(grid, textvariable=var, width=10, justify="right").grid(row=r, column=1, sticky="e", pady=2)
            self.field_vars[f"tyre_{key}"] = var
            r += 1

        ttk.Button(left, text="Save this setup", command=self._save_current).pack(fill="x", pady=(10, 0))

        right = ttk.Frame(self, style="Panel.TFrame", padding=14)
        right.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=10)
        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)
        rheader = ttk.Frame(right, style="Panel.TFrame")
        rheader.grid(row=0, column=0, sticky="ew")
        ttk.Label(rheader, text="Saved setups", style="Panel.TLabel", font=("SF Pro Display", 13, "bold")).pack(side="left")
        ttk.Button(rheader, text="Refresh", command=self.refresh_saved).pack(side="right")
        self.saved_list = tk.Listbox(right, bg="#11131a", fg=FG, borderwidth=0, highlightthickness=0, selectbackground="#3ea6ff")
        self.saved_list.grid(row=1, column=0, sticky="nsew", pady=(8, 0))
        self.saved_list.bind("<<ListboxSelect>>", self._on_saved_selected)

    # MARK: filling the form

    def _fill(self, setup: dict):
        for key, _label, is_float in FIELDS:
            value = setup.get(key)
            self.field_vars[key].set(("" if value is None else (f"{value:.2f}" if is_float else str(value))))
        pressures = setup.get("tyre_pressures", {})
        for key, _label in TYRE_FIELDS:
            value = pressures.get(key)
            self.field_vars[f"tyre_{key}"].set("" if value is None else f"{value:.1f}")

    def _new_blank(self):
        self.current_setup = None
        self.current_track = ""
        self.status_var.set("Blank setup - fill in the fields and save.")
        for var in self.field_vars.values():
            var.set("")

    def update_setup(self, setup: dict, track_name: str):
        """Called with the live setup received from the game - overwrites
        whatever was in the form, same as the setup screen updating live.
        """
        self.current_setup = setup
        self.current_track = track_name
        self.status_var.set(f"Live from {track_name} - team: {self.settings.team}")
        self._fill(setup)

    # MARK: saving

    def _collect_form(self) -> dict:
        def to_num(value: str, is_float: bool):
            value = value.strip()
            if not value:
                return 0.0 if is_float else 0
            return float(value) if is_float else int(float(value))

        setup = {key: to_num(self.field_vars[key].get(), is_float) for key, _label, is_float in FIELDS}
        setup["tyre_pressures"] = {
            key: to_num(self.field_vars[f"tyre_{key}"].get(), True) for key, _label in TYRE_FIELDS
        }
        return setup

    def _save_current(self):
        try:
            setup = self._collect_form()
        except ValueError:
            messagebox.showerror("Save setup", "One of the fields isn't a valid number.")
            return
        track = self.current_track or "Unknown track"
        path = save_setup(setup, self.settings.team, track, self.setups_dir)
        self.refresh_saved()
        messagebox.showinfo("Save setup", f"Saved as {path.name}")

    # MARK: saved list

    def refresh_saved(self):
        self._saved_paths = list_setups(self.setups_dir)
        self.saved_list.delete(0, "end")
        for p in self._saved_paths:
            data = load_setup(p)
            self.saved_list.insert("end", f"{data.get('team', '?')} - {data.get('track_name', '?')} - {data.get('saved_at', '')}")
        if not self._saved_paths:
            self.saved_list.insert("end", "(no saved setups yet)")

    def _on_saved_selected(self, _event):
        sel = self.saved_list.curselection()
        if not sel or not self._saved_paths:
            return
        data = load_setup(self._saved_paths[sel[0]])
        self.current_setup = data.get("setup", {})
        self.current_track = data.get("track_name", "")
        self._fill(self.current_setup)
        self.status_var.set(f"Viewing saved: {data.get('team')} - {data.get('track_name')} ({data.get('saved_at')}) - edit and save again to make a copy")
