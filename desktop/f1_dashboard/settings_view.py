"""The Settings tab: game year, favorite team (list depends on the year -
the real team lineup changed across F1 21-26), which optional channels to
record, and the UDP port to listen on.
"""

from __future__ import annotations

from tkinter import ttk

from .settings import RECORDING_CHANNELS, YEARS, teams_for_year


class SettingsView(ttk.Frame):
    def __init__(self, master, settings, on_port_changed=None):
        super().__init__(master, style="TFrame")
        self.settings = settings
        self.on_port_changed = on_port_changed
        self._build()

    def _build(self):
        wrap = ttk.Frame(self, padding=20)
        wrap.pack(fill="both", expand=True)

        game_panel = ttk.Frame(wrap, style="Panel.TFrame", padding=14)
        game_panel.pack(fill="x", pady=(0, 12))
        ttk.Label(game_panel, text="Game year", style="Panel.TLabel", font=("SF Pro Display", 13, "bold")).pack(anchor="w")
        ttk.Label(game_panel, text="Only affects which team names show up below - decoding itself is automatic for every F1 21-26 packet regardless of this.", style="Muted.TLabel", wraplength=500).pack(anchor="w", pady=(2, 8))
        self.year_box = ttk.Combobox(game_panel, values=[f"F1 {y}" for y in YEARS], state="readonly", width=10)
        self.year_box.set(f"F1 {self.settings.game_year}")
        self.year_box.pack(anchor="w")
        self.year_box.bind("<<ComboboxSelected>>", self._on_year_changed)

        team_panel = ttk.Frame(wrap, style="Panel.TFrame", padding=14)
        team_panel.pack(fill="x", pady=(0, 12))
        ttk.Label(team_panel, text="Team", style="Panel.TLabel", font=("SF Pro Display", 13, "bold")).pack(anchor="w")
        ttk.Label(team_panel, text="Used to label setups you save.", style="Muted.TLabel").pack(anchor="w", pady=(2, 8))
        self.team_box = ttk.Combobox(team_panel, values=teams_for_year(self.settings.game_year), state="readonly")
        self.team_box.set(self.settings.team if self.settings.team in teams_for_year(self.settings.game_year) else teams_for_year(self.settings.game_year)[0])
        self.team_box.pack(anchor="w")
        self.team_box.bind("<<ComboboxSelected>>", self._on_team_changed)

        port_panel = ttk.Frame(wrap, style="Panel.TFrame", padding=14)
        port_panel.pack(fill="x", pady=(0, 12))
        ttk.Label(port_panel, text="UDP port", style="Panel.TLabel", font=("SF Pro Display", 13, "bold")).pack(anchor="w")
        ttk.Label(port_panel, text="F1 games default to 20777 on the same machine - only change this if you set a different port in the game's telemetry settings.", style="Muted.TLabel", wraplength=500).pack(anchor="w", pady=(2, 8))
        row = ttk.Frame(port_panel, style="Panel.TFrame")
        row.pack(anchor="w")
        self.port_entry = ttk.Entry(row, width=8)
        self.port_entry.insert(0, str(self.settings.port))
        self.port_entry.pack(side="left")
        ttk.Button(row, text="Apply", command=self._apply_port).pack(side="left", padx=(8, 0))

        rec_panel = ttk.Frame(wrap, style="Panel.TFrame", padding=14)
        rec_panel.pack(fill="x")
        ttk.Label(rec_panel, text="What to record", style="Panel.TLabel", font=("SF Pro Display", 13, "bold")).pack(anchor="w")
        ttk.Label(rec_panel, text="Speed, throttle, brake, steering, gear, RPM and position are always recorded. Turn off what you don't need to keep lap files smaller.", style="Muted.TLabel", wraplength=500).pack(anchor="w", pady=(2, 8))
        self._channel_vars = {}
        for key, label in RECORDING_CHANNELS.items():
            var = ttk.Checkbutton(rec_panel, text=label, command=lambda k=key: self._on_channel_toggled(k))
            var.pack(anchor="w", pady=2)
            var.state(["!alternate"])
            var.state(["selected" if self.settings.records(key) else "!selected"])
            self._channel_vars[key] = var

    def _on_year_changed(self, _event):
        year = int(self.year_box.get().split()[-1])
        self.settings.game_year = year
        teams = teams_for_year(year)
        self.team_box.configure(values=teams)
        if self.settings.team not in teams:
            self.settings.team = teams[0]
            self.team_box.set(teams[0])
        self.settings.save()

    def _on_team_changed(self, _event):
        self.settings.team = self.team_box.get()
        self.settings.save()

    def _apply_port(self):
        try:
            port = int(self.port_entry.get())
        except ValueError:
            return
        self.settings.port = port
        self.settings.save()
        if self.on_port_changed:
            self.on_port_changed(port)

    def _on_channel_toggled(self, key: str):
        enabled = "selected" in self._channel_vars[key].state()
        self.settings.set_channel(key, enabled)
