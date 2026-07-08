# F1 Telemetry Dashboard (desktop)

A free, no-account, no-subscription live telemetry dashboard for F1 21-26.
Speed, gear, pedals, tyres, ERS, lap times, and a live-traced track map -
run it while you play, no setup beyond having the game point its telemetry
at your own machine (it already does, by default).

## Just want to run it - not a programmer

Go to the [Releases page](../../releases), download the file for your OS,
and run it:

- **Windows**: unzip, double-click `F1TelemetryDashboard.exe`. Windows
  SmartScreen will probably warn you it's from an unknown publisher (this
  isn't code-signed - that costs money I'm not putting into a free hobby
  tool) - click "More info" then "Run anyway".
- **macOS**: unzip, drag `F1TelemetryDashboard.app` anywhere, double-click.
  Same story as Windows: it's not notarized, so Gatekeeper will block the
  first launch. Right-click the app, choose "Open", confirm - after that it
  opens normally.

Then in the game, make sure telemetry is turned on and pointed at
`127.0.0.1` port `20777` (F1 games default to exactly this on the same
machine - you usually don't need to change anything). Start a session, the
dashboard fills in as data arrives.

## Running from source

Needs Python 3.9+ with a real, working Tk. **On macOS, don't use the
system `/usr/bin/python3`** (the one Xcode's command line tools install) -
Apple bundles a very old Tcl/Tk with it that renders a completely blank
window on recent macOS versions, silently, with no error. Get a Python that
has a proper Tcl/Tk instead:

```
brew install python-tk
/opt/homebrew/bin/python3.14 run.py
```

(or install Python from [python.org](https://www.python.org/downloads/),
which bundles a working Tcl/Tk too). Windows doesn't have this problem -
any normal Python install there is fine.

## Building the executable yourself

```
cd desktop
./build_macos.sh        # or build_windows.bat on Windows
```

`build_macos.sh` automatically looks for a Homebrew Python with a working
Tcl/Tk instead of the broken system one - see the note above. If you build
with the wrong Python, the resulting `.app` will look blank for anyone who
runs it, the same way it does from source.

Pushing a `vX.Y.Z` tag also builds both platforms automatically via GitHub
Actions and attaches them to a Release - see
`.github/workflows/build-desktop.yml`.

## Why tkinter and not something fancier

Because the whole point of this half of the repo is "download one file, it
just works" for someone who isn't a developer. Every extra GUI framework
dependency is another thing that can go wrong in someone's PyInstaller
build, and a bigger download. tkinter ships with Python, which means it
ships inside the built executable with zero extra fuss.

## What's not in here

No track background images, no driver photos, no team logos - all of that
in the original iOS app is either photography or official team branding,
and I didn't want to ship someone else's copyrighted assets into a public
MIT-licensed repo. The track map here is drawn live from your own car's
telemetry as you drive - which, if you think about it, is honestly a more
accurate map than a static image would be anyway.
