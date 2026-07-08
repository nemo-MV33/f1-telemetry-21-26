#!/usr/bin/env bash
# Builds a single-file macOS app - no Python needed to run it.
# Output lands in desktop/dist/F1TelemetryDashboard.app
set -euo pipefail
cd "$(dirname "$0")"

pip3 install -r requirements-build.txt
# --onedir (not --onefile) on macOS: PyInstaller's own docs say onefile +
# windowed .app bundles don't make sense together and this becomes a hard
# error in a future version. onedir still produces one double-clickable
# .app - the "one thing to download" experience is the same for the user.
pyinstaller --onedir --windowed --name F1TelemetryDashboard \
    --paths . --paths ../python \
    --collect-submodules f1_telemetry \
    --collect-submodules f1_dashboard \
    run.py

echo
echo "Done. Find it at dist/F1TelemetryDashboard.app"
