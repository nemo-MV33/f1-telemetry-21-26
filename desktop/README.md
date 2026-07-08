# F1 Telemetry Dashboard (desktop)

Free, no account, no subscription. Speed, pedals, gears, tyres, ERS, lap times, full telemetry charts, session recording, CSV export, car setups — for F1 21-26, on Windows and macOS.

## Just want to run it

[Releases page](../../releases) → download for your OS → run it.

- **Windows**: unzip, double-click `F1TelemetryDashboard.exe`. Unsigned, so SmartScreen will warn — "More info" → "Run anyway".
- **macOS**: unzip, double-click `F1TelemetryDashboard.app`. Unsigned, so right-click → "Open" → confirm the first time.

In-game telemetry just needs to be on, pointed at `127.0.0.1:20777` (the F1 games' default — usually nothing to change). Start a session, the dashboard fills in.

## Running from source

```
brew install python-tk   # macOS only — see note below
python3 run.py
```

**macOS gotcha**: don't use `/usr/bin/python3` (Xcode's system Python) — its bundled Tcl/Tk is so old it renders a blank window on recent macOS, silently. `brew install python-tk` or a python.org install both fix it. Windows doesn't have this problem.

## Building the executable

```
./build_macos.sh   # or build_windows.bat
```
Push a `vX.Y.Z` tag and GitHub Actions builds both platforms automatically (`.github/workflows/build-desktop.yml`).

## Why tkinter

Ships with Python — no extra dependency to break someone's build, no bigger download. The whole point here is "download one file, it works."

## What's not in here

No driver photos or team logos — that's photography/branding I don't have rights to redistribute. The track map is drawn live from your own car's telemetry instead of a static image (see `../tracks/` for real track shapes, MIT-licensed).
