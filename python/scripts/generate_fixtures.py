"""Regenerates fixtures/*.json from the same packets the test suite builds.

Run from the python/ directory: `python3 scripts/generate_fixtures.py`

This exists so the fixtures don't silently drift from what the reference
decoder actually does - if you change decoder.py and the fixtures should
change too, re-run this instead of hand-editing the JSON.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tests.test_decoder import (  # noqa: E402
    legacy_packet, modern_packet,
    _write_u16, _write_u32, _write_f32, _write_cstring,
)
from f1_telemetry import decode_packet  # noqa: E402

FIXTURES_DIR = Path(__file__).resolve().parent.parent.parent / "fixtures"


def _dump(name: str, data: bytearray):
    result = decode_packet(bytes(data))
    out = {
        "description": name,
        "input_hex": bytes(data).hex(),
        "expected": result,
    }
    path = FIXTURES_DIR / f"{name}.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote {path.relative_to(FIXTURES_DIR.parent)}")


def build_lap_2021():
    data = legacy_packet(2021, packet_id=2, size=24 + 22 * 43)
    base = 24
    _write_u32(data, base + 0, 88_500)
    _write_u32(data, base + 4, 11_200)
    _write_u16(data, base + 8, 28_300)
    _write_u16(data, base + 10, 31_900)
    data[base + 24] = 5
    data[base + 25] = 2
    data[base + 31] = 9
    return data


def build_lap_2023():
    data = modern_packet(2023, packet_id=2, size=29 + 22 * 50)
    base = 29
    _write_u16(data, base + 8, 29_000)
    _write_u16(data, base + 14, 1_500)
    data[base + 37] = 3
    data[base + 38] = 1
    return data


def build_participants_2021():
    data = legacy_packet(2021, packet_id=4, size=24 + 1 + 22 * 56)
    data[24] = 1
    first = 24 + 1
    data[first + 3] = 4
    _write_cstring(data, first + 7, "Hamilton", 32)
    return data


def build_car_status_2021():
    data = legacy_packet(2021, packet_id=7, size=24 + 22 * 47)
    base = 24
    _write_f32(data, base + 13, 3.2)
    _write_u16(data, base + 17, 11_500)
    _write_f32(data, base + 29, 1_800_000)
    data[base + 33] = 2
    _write_f32(data, base + 34, 150_000)
    _write_f32(data, base + 42, 2_000_000)
    return data


def build_car_damage_2021():
    data = legacy_packet(2021, packet_id=10, size=24 + 22 * 39)
    base = 24
    data[base + 24] = 10
    data[base + 31] = 40
    data[base + 32] = 50
    return data


def build_car_damage_2022():
    data = legacy_packet(2022, packet_id=10, size=24 + 22 * 42)
    base = 24
    data[base + 32] = 41
    data[base + 33] = 51
    return data


def main():
    FIXTURES_DIR.mkdir(exist_ok=True)
    _dump("lap_2021_flat_sectors", build_lap_2021())
    _dump("lap_2023_flat_delta", build_lap_2023())
    _dump("participants_2021_no_livery", build_participants_2021())
    _dump("car_status_2021_ers_offsets", build_car_status_2021())
    _dump("car_damage_2021_no_ers_fault", build_car_damage_2021())
    _dump("car_damage_2022_with_ers_fault", build_car_damage_2022())


if __name__ == "__main__":
    main()
