# Track data

Real track shapes and names for every F1 25/26 circuit, so you don't have to record your own by driving every track once.

- **`track_racinglines.json`** — actual racing line per track, `{trackId: [[x, z], ...]}` in game-world metres (same frame as live `worldPositionX/Z` telemetry).
- **`track_outlines.json`** — circuit centerline, same format, fallback for when you don't have a recorded racing line.
- **`track_names.json`** — `{trackId: {name, city}}`.
- **`rotation.json`** — per-track display-rotation fix in degrees (see the file's own comment).

## Attribution

The track shapes in `track_racinglines.json` and `track_outlines.json` are derived from [pits-n-giggles](https://github.com/ashwin-nat/pits-n-giggles) by Ashwin Natarajan, MIT licensed:

```
MIT License
Copyright (c) 2024 Ashwin Natarajan
```

`track_names.json` and `rotation.json` are original to this repo.
