#!/usr/bin/env bash
# Builds a single-file macOS app - no Python needed to run it.
# Output lands in desktop/dist/F1TelemetryDashboard.app
set -euo pipefail
cd "$(dirname "$0")"

# IMPORTANT: do NOT build with macOS's built-in /usr/bin/python3. Apple ships
# an ancient, half-broken system Tcl/Tk with it that renders completely
# blank windows on recent macOS versions - the built app would look "broken"
# for anyone using it, silently. Use a Python that has a real, current
# Tcl/Tk (Homebrew's python-tk formula, or python.org's installer).
PY=python3
for candidate in /opt/homebrew/bin/python3.14 /opt/homebrew/bin/python3 /usr/local/bin/python3.14 /usr/local/bin/python3; do
    if [ -x "$candidate" ] && "$candidate" -c "import tkinter" >/dev/null 2>&1; then
        PY="$candidate"
        break
    fi
done
if ! "$PY" -c "import tkinter" >/dev/null 2>&1; then
    echo "error: $PY has no working tkinter. Install one with:"
    echo "  brew install python-tk"
    echo "or use the python.org installer (it bundles a working Tcl/Tk)."
    exit 1
fi
echo "Building with: $PY ($("$PY" -c 'import tkinter,sys; print("Tcl/Tk", tkinter.TkVersion, "-", sys.version.split()[0])'))"

"$PY" -m pip install -r requirements-build.txt
# --onedir (not --onefile) on macOS: PyInstaller's own docs say onefile +
# windowed .app bundles don't make sense together and this becomes a hard
# error in a future version. onedir still produces one double-clickable
# .app - the "one thing to download" experience is the same for the user.
"$PY" -m PyInstaller --onedir --windowed --name F1TelemetryDashboard \
    --paths . --paths ../python \
    --collect-submodules f1_telemetry \
    --collect-submodules f1_dashboard \
    run.py

echo
echo "Done. Find it at dist/F1TelemetryDashboard.app"
