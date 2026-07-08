"""Persisted app settings - the desktop equivalent of Northly F1's
`AppSettings` (recording channel toggles, favorite team, game year). Backed
by one small JSON file instead of `UserDefaults`, since that's the closest
per-platform equivalent for "small local key-value store" on desktop.

Note there's no "which game format to decode" setting here, unlike Northly
F1's Settings screen - the desktop decoder auto-detects the year from every
packet's own header (`packetFormat`), so there's nothing to pick for that.
The year selector below exists purely because the TEAM LINEUP changed
across F1 21-26 in real life, and picking the wrong year would show retired/
future teams that don't match what's actually on screen in an old game.
"""

from __future__ import annotations

import json
from pathlib import Path

SETTINGS_PATH = Path.home() / "F1TelemetryDashboard" / "settings.json"

# Optional per-sample channels the user can turn off to shrink recordings -
# same six as Northly F1's `RecordingChannel` (its 7th, "aero", has no
# decoded field on the desktop side yet, so it's left out here).
RECORDING_CHANNELS = {
    "tyre_surface": "Tyre surface temperature",
    "tyre_inner": "Tyre inner temperature",
    "brake_temp": "Brake temperature",
    "engine_temp": "Engine temperature",
    "tyre_pressure": "Tyre pressure",
    "gforce": "G-force",
}

# Real-world team lineup per season - who was actually racing changed a fair
# bit across F1 21-26 (Alfa Romeo -> Kick Sauber -> Audi, AlphaTauri -> RB ->
# Racing Bulls, Cadillac joining for 2026), so "which teams exist" has to be
# a function of the selected year, not one fixed list.
TEAMS_BY_YEAR = {
    2021: ["Mercedes", "Red Bull Racing", "Ferrari", "McLaren", "Alpine",
           "AlphaTauri", "Aston Martin", "Williams", "Alfa Romeo Racing", "Haas"],
    2022: ["Mercedes", "Red Bull Racing", "Ferrari", "McLaren", "Alpine",
           "AlphaTauri", "Aston Martin", "Williams", "Alfa Romeo Racing", "Haas"],
    2023: ["Mercedes", "Red Bull Racing", "Ferrari", "McLaren", "Alpine",
           "AlphaTauri", "Aston Martin", "Williams", "Alfa Romeo Racing", "Haas"],
    2024: ["Mercedes", "Red Bull Racing", "Ferrari", "McLaren", "Alpine",
           "RB", "Aston Martin", "Williams", "Kick Sauber", "Haas"],
    2025: ["Mercedes", "Red Bull Racing", "Ferrari", "McLaren", "Alpine",
           "Racing Bulls", "Aston Martin", "Williams", "Kick Sauber", "Haas"],
    2026: ["Mercedes", "Red Bull Racing", "Ferrari", "McLaren", "Alpine",
           "Racing Bulls", "Aston Martin", "Williams", "Audi", "Haas", "Cadillac"],
}

YEARS = sorted(TEAMS_BY_YEAR.keys())


def teams_for_year(year: int) -> list:
    return TEAMS_BY_YEAR.get(year, TEAMS_BY_YEAR[YEARS[-1]])


class AppSettings:
    def __init__(self, path: Path = SETTINGS_PATH):
        self.path = path
        self.port = 20777
        self.game_year = YEARS[-1]
        self.team = teams_for_year(self.game_year)[0]
        self.disabled_channels: set = set()
        self._load()

    def _load(self):
        if not self.path.exists():
            return
        try:
            data = json.loads(self.path.read_text())
        except (json.JSONDecodeError, OSError):
            return
        self.port = data.get("port", self.port)
        self.game_year = data.get("game_year", self.game_year)
        self.team = data.get("team", self.team)
        self.disabled_channels = set(data.get("disabled_channels", []))

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps({
            "port": self.port,
            "game_year": self.game_year,
            "team": self.team,
            "disabled_channels": sorted(self.disabled_channels),
        }, indent=2))

    def records(self, channel: str) -> bool:
        return channel not in self.disabled_channels

    def set_channel(self, channel: str, enabled: bool):
        if enabled:
            self.disabled_channels.discard(channel)
        else:
            self.disabled_channels.add(channel)
        self.save()
