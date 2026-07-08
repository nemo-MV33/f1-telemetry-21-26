@echo off
REM Builds a single-file Windows executable - no Python needed to run it.
REM Output lands in desktop\dist\F1TelemetryDashboard.exe

pip install -r requirements-build.txt
pyinstaller --onefile --windowed --name F1TelemetryDashboard ^
    --paths . --paths ..\python ^
    --collect-submodules f1_telemetry ^
    --collect-submodules f1_dashboard ^
    run.py

echo.
echo Done. Find it at dist\F1TelemetryDashboard.exe
