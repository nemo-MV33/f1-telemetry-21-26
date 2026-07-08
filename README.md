# f1-telemetry-21-26

A spec doc and reference decoder for the UDP telemetry protocol used by EA's
F1 games, covering F1 21 through F1 26.

I built this while working on Northly F1, an iOS telemetry app of mine.
It's currently in App Store review - not live yet, I'll drop the link here
once it's approved. Worth saying up front: it's going to be the first
telemetry app in this space that's fully free, no subscription, no paywalled
features, nothing. Most of what's out there charges monthly for basically
the same live-dashboard idea.

That app only needed F1 25 and F1 26, but a lot of people are still playing
the older games, and it turns out there isn't really one good place anymore
to find out how their UDP packets are laid out - the old Codemasters forum
threads that used to host the official PDFs redirect to a generic EA support
page now, and what's left is a handful of unofficial GitHub repos, each
covering a year or two, none of them agreeing on struct sizes.

So this is that: one place with all six years, the differences between them
called out explicitly, a Python decoder you can actually import and run, and
byte-level test fixtures so you can check your own implementation against
mine in whatever language you're writing it in.

Also in here: a free desktop app for anyone who isn't on iOS - most F1
players are on PC, and until Northly F1 clears App Store review they don't
have anywhere to get this at all. See `desktop/README.md` - short version,
download it from Releases, double-click, no Python or programming knowledge
needed.

## What's here

- **`spec/`** - byte offset tables per packet type (header, motion, lap data,
  participants, car status, car damage, car telemetry), with the differences
  between years written out instead of six separate near-identical docs.
- **`python/`** - a small, dependency-free reference decoder. `pip install`
  isn't even required to try it, it's plain stdlib.
- **`desktop/`** - a free live telemetry dashboard built on top of that
  decoder, packaged as a plain Windows/macOS executable - the point of this
  whole side of the repo, honestly, since not everyone playing F1 owns an
  Apple device.
- **`fixtures/`** - JSON files pairing a raw packet (as hex) with what a
  correct decoder should produce for it, for testing implementations in
  other languages against.

## Using the Python decoder

```python
import socket
from f1_telemetry import decode_packet

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", 20777))

while True:
    data, _ = sock.recvfrom(2048)
    result = decode_packet(data)
    if result is not None:
        print(result)
```

No dependencies, so no install step is strictly required - just make sure
`python/` is on your path, or run `pip install -e python/` if you'd rather
have it importable from anywhere.

## Running the tests

```
cd python
python3 -m unittest discover tests
```

Plain stdlib `unittest`, on purpose - I didn't want anyone's first
contribution to be blocked on `pip install pytest` failing in some locked-down
CI runner.

## How much of this can I actually trust

F1 25 and F1 26 are checked against a real, shipping app that decodes them
live. F1 21 through 24 are reconstructed from other people's reverse
engineering, cross-checked against each other - I don't have copies of those
games to test against directly anymore. See `spec/README.md` for the full
rundown of what's solid and what's a best guess. If you're still playing one
of the older games and can confirm or fix something here, that's the single
most useful contribution this repo could get.

## What's not here

This only decodes the packet types Northly F1 actually needs: motion, lap
data, participants, car telemetry, car status, car damage. Session, event,
car setups, tyre sets, and the rest of the packet types aren't decoded yet -
the header parsing and packetId dispatch are there, so adding one is mostly
a matter of copying the pattern for an existing packet type and filling in
the offsets from the spec docs (or from a PR to `spec/` if they're not there
yet either).

## License

MIT, see `LICENSE`.
