"""These mirror the Swift test suite in the Northly F1 repo almost line for
line - same byte layouts, same assertions. Keeping the two in sync is the
whole point: if this ever disagrees with the Swift decoder, one of the two
implementations has a bug worth finding.

Runs with plain stdlib unittest on purpose (`python3 -m unittest discover
tests`) - no pytest, no extra install step for anyone who wants to check a
PR.
"""

import struct
import unittest

from f1_telemetry import decode_packet


def _blank(size: int) -> bytearray:
    return bytearray(size)


def _write_u16(buf: bytearray, offset: int, value: int):
    struct.pack_into("<H", buf, offset, value)


def _write_u32(buf: bytearray, offset: int, value: int):
    struct.pack_into("<I", buf, offset, value)


def _write_f32(buf: bytearray, offset: int, value: float):
    struct.pack_into("<f", buf, offset, value)


def _write_cstring(buf: bytearray, offset: int, value: str, length: int):
    raw = value.encode("utf-8")[: length - 1]
    buf[offset: offset + len(raw)] = raw
    buf[offset + len(raw): offset + length] = bytes(length - len(raw))


def legacy_packet(fmt: int, packet_id: int, size: int, player_car_index: int = 0) -> bytearray:
    """F1 21/22: 24-byte header."""
    buf = _blank(size)
    _write_u16(buf, 0, fmt)
    buf[2] = 1
    buf[3] = 0
    buf[4] = 1
    buf[5] = packet_id
    buf[22] = player_car_index
    buf[23] = 255
    return buf


def modern_packet(fmt: int, packet_id: int, size: int, player_car_index: int = 0) -> bytearray:
    """F1 23-26: 29-byte header."""
    buf = _blank(size)
    _write_u16(buf, 0, fmt)
    buf[2] = fmt % 100
    buf[3] = 1
    buf[5] = 1
    buf[6] = packet_id
    buf[27] = player_car_index
    buf[28] = 255
    return buf


class DecoderTests(unittest.TestCase):
    def test_header_2022_is_24_bytes(self):
        data = legacy_packet(2022, packet_id=6, size=24 + 22 * 60, player_car_index=1)
        _write_u16(data, 24 + 1 * 60, 310)  # speed
        result = decode_packet(bytes(data))
        self.assertEqual(result["header"]["packet_format"], 2022)
        self.assertEqual(result["header"]["player_car_index"], 1)
        self.assertEqual(result["car_telemetry"]["speed_kph"], 310)

    def test_header_2023_is_29_bytes(self):
        data = modern_packet(2023, packet_id=6, size=29 + 22 * 60, player_car_index=2)
        _write_u16(data, 29 + 2 * 60, 280)
        result = decode_packet(bytes(data))
        self.assertEqual(result["header"]["packet_format"], 2023)
        self.assertEqual(result["car_telemetry"]["speed_kph"], 280)

    def test_lap_data_2021_flat_sectors_no_delta(self):
        data = legacy_packet(2021, packet_id=2, size=24 + 22 * 43)
        base = 24
        _write_u32(data, base + 0, 88_500)   # lastLapTimeInMS
        _write_u32(data, base + 4, 11_200)   # currentLapTimeInMS
        _write_u16(data, base + 8, 28_300)   # sector1TimeInMS, flat
        _write_u16(data, base + 10, 31_900)  # sector2TimeInMS, flat
        data[base + 24] = 5   # carPosition
        data[base + 25] = 2   # currentLapNum
        data[base + 31] = 9   # warnings (combined)

        result = decode_packet(bytes(data))["lap_data"]
        self.assertEqual(result["car_position"], 5)
        self.assertEqual(result["current_lap_num"], 2)
        self.assertAlmostEqual(result["last_lap_time"], 88.5, places=3)
        self.assertAlmostEqual(result["sector1_time"], 28.3, places=3)
        self.assertAlmostEqual(result["sector2_time"], 31.9, places=3)
        self.assertEqual(result["delta_to_car_in_front"], 0)
        self.assertEqual(result["total_warnings"], 9)
        self.assertEqual(result["corner_cutting_warnings"], 0)

    def test_lap_data_2023_flat_delta_no_minutes_part(self):
        data = modern_packet(2023, packet_id=2, size=29 + 22 * 50)
        base = 29
        _write_u16(data, base + 8, 29_000)   # sector1TimeMS
        _write_u16(data, base + 14, 1_500)   # deltaToFront, flat ms
        data[base + 37] = 3   # totalWarnings
        data[base + 38] = 1   # cornerCuttingWarnings

        result = decode_packet(bytes(data))["lap_data"]
        self.assertAlmostEqual(result["sector1_time"], 29.0, places=3)
        self.assertAlmostEqual(result["delta_to_car_in_front"], 1.5, places=3)
        self.assertEqual(result["total_warnings"], 3)
        self.assertEqual(result["corner_cutting_warnings"], 1)

    def test_participants_2021_has_no_livery_colours(self):
        data = legacy_packet(2021, packet_id=4, size=24 + 1 + 22 * 56)
        data[24] = 1
        first = 24 + 1
        data[first + 3] = 4  # teamId
        _write_cstring(data, first + 7, "Hamilton", 32)
        # bytes past the real struct where a modern-year livery colour would
        # live, deliberately non-zero to prove they're never read as one
        data[first + 44] = 3
        data[first + 45] = 255

        result = decode_packet(bytes(data))["participants"]
        self.assertEqual(result[0]["name"], "Hamilton")
        self.assertEqual(result[0]["team_id"], 4)
        self.assertIsNone(result[0]["livery_color"])

    def test_car_status_2021_ers_offsets(self):
        data = legacy_packet(2021, packet_id=7, size=24 + 22 * 47)
        base = 24
        _write_f32(data, base + 13, 3.2)             # fuelRemainingLaps (stable)
        _write_u16(data, base + 17, 11_500)          # maxRPM
        _write_f32(data, base + 29, 1_800_000)       # ersStoreEnergy (2021 offset)
        data[base + 33] = 2                            # ersDeployMode (2021 offset)
        _write_f32(data, base + 34, 150_000)         # ersHarvestedThisLapMGUK (2021 offset)
        _write_f32(data, base + 42, 2_000_000)       # ersDeployedThisLap (2021 offset)

        result = decode_packet(bytes(data))["car_status"]
        self.assertAlmostEqual(result["fuel_remaining_laps"], 3.2, places=3)
        self.assertEqual(result["max_rpm"], 11_500)
        self.assertAlmostEqual(result["ers_store_energy"], 1_800_000, delta=1)
        self.assertEqual(result["ers_deploy_mode"], 2)
        self.assertAlmostEqual(result["ers_harvested_this_lap_mguk"], 150_000, delta=1)
        self.assertAlmostEqual(result["ers_deployed_this_lap"], 2_000_000, delta=1)

    def test_car_damage_2021_has_no_ers_fault_shift(self):
        data = legacy_packet(2021, packet_id=10, size=24 + 22 * 39)
        base = 24
        data[base + 24] = 10  # frontLeftWing
        data[base + 31] = 40  # gearbox, 2021 offset (no ersFault before it)
        data[base + 32] = 50  # engine, 2021 offset

        result = decode_packet(bytes(data))["car_damage"]
        self.assertEqual(result["front_left_wing_damage"], 10)
        self.assertEqual(result["gearbox_damage"], 40)
        self.assertEqual(result["engine_damage"], 50)

    def test_car_damage_2022_has_ers_fault_shift(self):
        data = legacy_packet(2022, packet_id=10, size=24 + 22 * 42)
        base = 24
        data[base + 32] = 41  # gearbox, one byte later than 2021
        data[base + 33] = 51  # engine

        result = decode_packet(bytes(data))["car_damage"]
        self.assertEqual(result["gearbox_damage"], 41)
        self.assertEqual(result["engine_damage"], 51)

    def test_unknown_packet_format_returns_none(self):
        data = legacy_packet(2020, packet_id=6, size=100)
        self.assertIsNone(decode_packet(bytes(data)))

    def test_car_setup_decodes_stable_offsets(self):
        # CarSetupData is unchanged across every supported year - checked
        # here against F1 21 (legacy header) to also confirm the header
        # size doesn't throw the payload offset off.
        data = legacy_packet(2021, packet_id=5, size=24 + 22 * 50)
        base = 24
        data[base + 0] = 35   # front wing
        data[base + 1] = 40   # rear wing
        data[base + 27] = 55  # brake bias
        _write_f32(data, base + 4, -3.0)  # front camber

        result = decode_packet(bytes(data))["car_setup"]
        self.assertEqual(result["front_wing"], 35)
        self.assertEqual(result["rear_wing"], 40)
        self.assertEqual(result["brake_bias"], 55)
        self.assertAlmostEqual(result["front_camber"], -3.0, places=3)


if __name__ == "__main__":
    unittest.main()
