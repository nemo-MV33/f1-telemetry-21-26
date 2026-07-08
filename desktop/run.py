"""Entry point. `python3 run.py` runs the dashboard straight from source -
this is also what PyInstaller builds into the downloadable executable.
"""

import sys
from pathlib import Path

# So `f1_telemetry` (the decoder package, lives one level up in python/)
# resolves whether this is run from source or bundled by PyInstaller.
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))

from f1_dashboard.app import main  # noqa: E402

if __name__ == "__main__":
    main()
