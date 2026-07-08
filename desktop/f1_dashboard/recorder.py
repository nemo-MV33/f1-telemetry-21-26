"""Records completed laps to disk as plain JSON, one file per lap, grouped
into a session folder per track/session-type. Mirrors what Northly F1 does
on iOS (SessionStorage) at a much smaller scale - no SwiftData/CloudKit
here, just files a Sessions tab can list back out.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

SESSIONS_DIR = Path.home() / "F1TelemetryDashboard" / "sessions"


class SessionRecorder:
    def __init__(self, sessions_dir: Path = SESSIONS_DIR):
        self.sessions_dir = sessions_dir
        self.session_dir: Path | None = None
        self._session_key = None
        self.current_lap_num: int | None = None
        self.lap_samples: list[dict] = []

    def on_session(self, session: dict, track_name: str):
        key = (session["track_id"], session["session_type"])
        if key == self._session_key:
            return
        self._session_key = key
        ts = time.strftime("%Y-%m-%d_%H-%M-%S")
        safe_track = track_name.replace(" ", "_").replace("/", "-")
        folder = self.sessions_dir / f"{ts}_{safe_track}"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "meta.json").write_text(json.dumps({
            "track_name": track_name,
            "track_id": session["track_id"],
            "session_type": session["session_type"],
            "started_at": ts,
        }, indent=2))
        self.session_dir = folder
        self.current_lap_num = None
        self.lap_samples = []

    def on_telemetry_sample(self, sample: dict):
        if self.session_dir is None:
            return
        self.lap_samples.append(sample)

    def on_lap_data(self, lap: dict, sector1: float = 0.0, sector2: float = 0.0, sector3: float = 0.0):
        if self.session_dir is None:
            return
        num = lap["current_lap_num"]
        if self.current_lap_num is None:
            self.current_lap_num = num
            return
        if num != self.current_lap_num:
            self._flush_lap(lap["last_lap_time"], sector1, sector2, sector3)
            self.current_lap_num = num

    def _flush_lap(self, lap_time: float, sector1: float, sector2: float, sector3: float):
        if not self.lap_samples or self.session_dir is None:
            return
        # Majority compound across the lap's own samples, same idea as
        # Northly F1's `lapCompound(from:fallback:)` - avoids a pit-stop's
        # compound-change packet racing against the lap-boundary read and
        # mislabeling the whole lap by whichever one landed first.
        compounds = [s["compound"] for s in self.lap_samples if s.get("compound") is not None]
        compound = max(set(compounds), key=compounds.count) if compounds else None
        data = {
            "lap_number": self.current_lap_num,
            "lap_time": lap_time,
            "sector1": sector1,
            "sector2": sector2,
            "sector3": sector3,
            "compound": compound,
            "samples": self.lap_samples,
        }
        path = self.session_dir / f"lap_{self.current_lap_num:02d}.json"
        path.write_text(json.dumps(data))
        self.lap_samples = []


def list_sessions(sessions_dir: Path = SESSIONS_DIR) -> list[Path]:
    if not sessions_dir.exists():
        return []
    return sorted((p for p in sessions_dir.iterdir() if p.is_dir()), reverse=True)


def list_laps(session_dir: Path) -> list[Path]:
    return sorted(session_dir.glob("lap_*.json"))


def load_json(path: Path) -> dict:
    return json.loads(path.read_text())
