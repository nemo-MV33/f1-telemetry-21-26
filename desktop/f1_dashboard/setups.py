"""Saved car setups - the desktop equivalent of Northly F1's Setups tab.
One JSON file per save, tagged with team + track so they're easy to tell
apart in the list.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

SETUPS_DIR = Path.home() / "F1TelemetryDashboard" / "setups"


def save_setup(setup: dict, team: str, track_name: str, setups_dir: Path = SETUPS_DIR) -> Path:
    setups_dir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y-%m-%d_%H-%M-%S")
    safe_track = track_name.replace(" ", "_").replace("/", "-")
    safe_team = team.replace(" ", "_")
    path = setups_dir / f"{safe_team}_{safe_track}_{ts}.json"
    path.write_text(json.dumps({
        "team": team,
        "track_name": track_name,
        "saved_at": ts,
        "setup": setup,
    }, indent=2))
    return path


def list_setups(setups_dir: Path = SETUPS_DIR) -> list[Path]:
    if not setups_dir.exists():
        return []
    return sorted(setups_dir.glob("*.json"), reverse=True)


def load_setup(path: Path) -> dict:
    return json.loads(path.read_text())
