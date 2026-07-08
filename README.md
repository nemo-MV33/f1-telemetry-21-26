# f1-telemetry-21-26

Everything you need to read the UDP telemetry EA's F1 games broadcast, for every year from F1 21 to F1 26 — spec, a Python decoder, test fixtures, real track data, and a free desktop dashboard.

I built this alongside Northly F1, an iOS telemetry app of mine (in App Store review, link coming once it's live — free, no subscription). That app only needs F1 25/26; this repo exists for everyone still on older games, and for anyone building their own tool who doesn't want to reverse-engineer six years of byte offsets from scratch.

## What's here

- **`spec/`** — byte offsets for every packet type, per year, with the differences called out. See `spec/README.md` for how much of this is verified vs. best-effort (short version: F1 25/26 solid, F1 21-24 reconstructed from community sources).
- **`python/`** — a small, dependency-free reference decoder.
- **`tracks/`** — real track shape/racing-line coordinates and names for every circuit, so you don't have to record your own. Track geometry is originally from [pits-n-giggles](https://github.com/ashwin-nat/pits-n-giggles) (MIT, © Ashwin Natarajan) — see `tracks/README.md`.
- **`desktop/`** — a free live telemetry dashboard (Windows/macOS), no server, no account. See `desktop/README.md`.
- **`fixtures/`** — byte-in / decoded-out JSON pairs for testing your own decoder against this one.

## Quick start

```python
from f1_telemetry import decode_packet
result = decode_packet(raw_udp_bytes)  # None if not a packet type this decodes yet
```

```
cd python && python3 -m unittest discover tests
```

## License

MIT (`LICENSE`). Track data has its own attribution — see `tracks/README.md`.
