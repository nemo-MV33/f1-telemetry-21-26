# F1 21-26 UDP telemetry spec notes

EA's F1 games (F1 21 through F1 26) broadcast a UDP telemetry stream that
every third-party dashboard, overlay, and app relies on. The problem: the
official spec PDFs used to live on the Codemasters forums, and that forum is
gone now - links redirect to a generic EA Answers page. What's left is
scattered across GitHub repos maintained by individual hobbyists, each
covering one or two game years, none of them cross-checked against each
other.

This is an attempt to put the whole 2021-2026 range in one place, with the
differences between years called out explicitly instead of buried in a diff
between two separate READMEs.

## How confident is this, really

F1 25 and F1 26 here were checked against a real app that decodes them live
(a telemetry dashboard for iOS) and have test coverage against a running
game. F1 21-24 could not be checked the same way - I don't have copies of
those games anymore, and I doubt many people do at this point. Those years
are reconstructed from the community parsers linked below, cross-checked
against each other and against whichever fields are known to be stable
across every year (traction control, brake bias, RPM fields - things that
haven't moved in six years of these games). Where two sources disagreed on a
struct's total declared size but agreed on every individual field's offset
and size, I trusted the field-by-field sum over the declared total - the
totals turned out to be the less reliable number more than once while
putting this together.

If you actually still have F1 21, 22, 23, or 24 installed and can throw real
packets at the reference decoder, please do - that's worth more than any
amount of cross-referencing old READMEs. Open an issue or a PR with what you
found.

Sources this was built from:
- `raweceek-temeletry/f1-2021-udp`, `f1-22-udp`, `f1-23-udp` on GitHub
- `MacManley/f1-23-udp`, `f1-24-udp`, `f1-25-udp` on GitHub

## Layout

- [`header.md`](header.md) - the two header formats (24-byte legacy vs 29-byte modern)
- [`lap-data.md`](lap-data.md) - how lap data grew from flat sector times to ms+minutes splits
- [`participants.md`](participants.md) - driver/team info, and when livery colours were added
- [`car-status.md`](car-status.md) - ERS/fuel/tyre status, where the ERS fields moved
- [`car-damage.md`](car-damage.md) - damage struct, where `m_ersFault` and the 25/26 brake-damage precision bump shifted things
- [`motion.md`](motion.md) and [`car-telemetry.md`](car-telemetry.md) - the two structs that barely changed across all six years

Every table uses byte offsets **relative to the start of that packet type's
per-car element**, not the whole UDP payload - add the packet's header size
(24 or 29, see `header.md`) plus `car_index * stride` to get an absolute
offset.

Machine-readable versions of the same numbers: [`../python/f1_telemetry/layouts.py`](../python/f1_telemetry/layouts.py).
