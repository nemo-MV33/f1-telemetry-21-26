"""Decodes raw F1 21-26 UDP telemetry packets into plain dicts.

This is a Python port of the Swift decoder in Northly F1 (an iOS telemetry
app), kept field-for-field identical on purpose so the two stay in sync and
so this can act as a second, independent implementation to check the spec
docs against.

Usage:

    from f1_telemetry import decode_packet

    result = decode_packet(raw_udp_bytes)
    if result is not None:
        print(result["packet_id"], result["header"])
"""

from __future__ import annotations

import struct

from .layouts import LAYOUTS

# packetId values, stable across every supported year.
PACKET_MOTION = 0
PACKET_SESSION = 1
PACKET_LAP_DATA = 2
PACKET_EVENT = 3
PACKET_PARTICIPANTS = 4
PACKET_CAR_SETUPS = 5
PACKET_CAR_TELEMETRY = 6
PACKET_CAR_STATUS = 7
PACKET_CAR_DAMAGE = 10


def _u8(data, offset):
    return data[offset]


def _i8(data, offset):
    return struct.unpack_from("<b", data, offset)[0]


def _u16(data, offset):
    return struct.unpack_from("<H", data, offset)[0]


def _u32(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def _f32(data, offset):
    return struct.unpack_from("<f", data, offset)[0]


def decode_header(data: bytes) -> dict:
    """F1 21/22 use a 24-byte header (no gameYear/overallFrameIdentifier -
    everything from sessionTime onward sits 5 bytes earlier). F1 23 onward
    use the 29-byte header. `packetFormat` (always the first 2 bytes) is
    what tells you which one you're looking at.
    """
    packet_format = _u16(data, 0)
    if packet_format in (2021, 2022):
        return {
            "packet_format": packet_format,
            "game_year": packet_format % 100,
            "packet_id": _u8(data, 5),
            "session_uid": struct.unpack_from("<Q", data, 6)[0],
            "session_time": _f32(data, 14),
            "frame_identifier": _u32(data, 18),
            "player_car_index": _u8(data, 22),
            "secondary_player_car_index": _u8(data, 23),
            "header_size": 24,
        }
    return {
        "packet_format": packet_format,
        "game_year": _u8(data, 2),
        "packet_id": _u8(data, 6),
        "session_uid": struct.unpack_from("<Q", data, 7)[0],
        "session_time": _f32(data, 15),
        "frame_identifier": _u32(data, 19),
        "player_car_index": _u8(data, 27),
        "secondary_player_car_index": _u8(data, 28),
        "header_size": 29,
    }


def decode_packet(data: bytes) -> dict | None:
    """Top-level entry point. Returns None for packet types this reference
    implementation doesn't decode yet (session, event, setups, ...) or for a
    packet_format that isn't one of 2021-2026.
    """
    header = decode_header(data)
    layout = LAYOUTS.get(header["packet_format"])
    if layout is None:
        return None

    packet_id = header["packet_id"]
    if packet_id == PACKET_SESSION:
        return {"header": header, "packet_id": packet_id, "session": decode_session(data, header)}
    if packet_id == PACKET_MOTION:
        car = header["player_car_index"]
        return {"header": header, "packet_id": packet_id, "motion": decode_motion(data, layout, car)}
    if packet_id == PACKET_LAP_DATA:
        car = header["player_car_index"]
        return {"header": header, "packet_id": packet_id, "lap_data": decode_lap(data, layout, car)}
    if packet_id == PACKET_PARTICIPANTS:
        return {"header": header, "packet_id": packet_id, "participants": decode_participants(data, layout)}
    if packet_id == PACKET_CAR_SETUPS:
        car = header["player_car_index"]
        return {"header": header, "packet_id": packet_id, "car_setup": decode_car_setup(data, layout, car)}
    if packet_id == PACKET_CAR_TELEMETRY:
        car = header["player_car_index"]
        return {"header": header, "packet_id": packet_id, "car_telemetry": decode_car_telemetry(data, layout, car)}
    if packet_id == PACKET_CAR_STATUS:
        car = header["player_car_index"]
        return {"header": header, "packet_id": packet_id, "car_status": decode_car_status(data, layout, car)}
    if packet_id == PACKET_CAR_DAMAGE:
        car = header["player_car_index"]
        return {"header": header, "packet_id": packet_id, "car_damage": decode_car_damage(data, layout, car)}
    return {"header": header, "packet_id": packet_id}


def decode_session(data: bytes, header: dict) -> dict:
    """These offsets are the same in every supported year - weather/temps/
    trackId/sessionType sit right at the start of the Session packet and
    haven't moved since F1 21."""
    base = header["header_size"]
    return {
        "weather": _u8(data, base + 0),
        "track_temperature": _i8(data, base + 1),
        "air_temperature": _i8(data, base + 2),
        "total_laps": _u8(data, base + 3),
        "session_type": _u8(data, base + 6),
        "track_id": _i8(data, base + 7),
        "session_time_left": _u16(data, base + 9),
        "session_duration": _u16(data, base + 11),
    }


def decode_motion(data: bytes, layout, car_index: int) -> dict:
    base = layout.header_size + car_index * layout.motion_stride
    g_lat_offset = base + layout.motion_g_force_lat_offset
    g_lat = _f32(data, g_lat_offset)
    g_lon = _f32(data, g_lat_offset + 4)
    return {
        "world_position_x": _f32(data, base + 0),
        "world_position_z": _f32(data, base + 8),
        "g_force_lateral": g_lat,
        "g_force_longitudinal": g_lon,
    }


def decode_lap(data: bytes, layout, car_index: int) -> dict:
    lap = layout.lap
    base = layout.header_size + car_index * lap.stride

    def ms_and_min(ms_offset, min_offset):
        ms = _u16(data, base + ms_offset)
        minutes = _u8(data, base + min_offset) if min_offset >= 0 else 0
        return ms / 1000 + minutes * 60

    sector1 = ms_and_min(lap.sector1_time_ms, lap.sector1_time_min)
    sector2 = ms_and_min(lap.sector2_time_ms, lap.sector2_time_min)
    delta_front = ms_and_min(lap.delta_to_front_ms, lap.delta_to_front_min) if lap.delta_to_front_ms >= 0 else 0
    delta_leader = ms_and_min(lap.delta_to_leader_ms, lap.delta_to_leader_min) if lap.delta_to_leader_ms >= 0 else 0

    return {
        "last_lap_time": _u32(data, base + lap.last_lap_time_ms) / 1000,
        "current_lap_time": _u32(data, base + lap.current_lap_time_ms) / 1000,
        "sector1_time": sector1,
        "sector2_time": sector2,
        "delta_to_car_in_front": delta_front,
        "delta_to_leader": delta_leader,
        "lap_distance": _f32(data, base + lap.lap_distance),
        "car_position": _u8(data, base + lap.car_position),
        "current_lap_num": _u8(data, base + lap.current_lap_num),
        "pit_status": _u8(data, base + lap.pit_status),
        "num_pit_stops": _u8(data, base + lap.num_pit_stops),
        "sector": _u8(data, base + lap.sector),
        "penalties": _u8(data, base + lap.penalties),
        "total_warnings": _u8(data, base + lap.total_warnings),
        "corner_cutting_warnings": _u8(data, base + lap.corner_cutting_warnings) if lap.corner_cutting_warnings >= 0 else 0,
        "unserved_drive_through": _u8(data, base + lap.unserved_drive_through),
        "unserved_stop_go": _u8(data, base + lap.unserved_stop_go),
        "result_status": _u8(data, base + lap.result_status),
    }


def decode_participants(data: bytes, layout) -> list[dict]:
    count = _u8(data, layout.header_size)
    participants = []
    for index in range(min(count, layout.max_cars)):
        base = layout.header_size + 1 + index * layout.participant_stride

        if layout.participant_ids_are_16bit:
            team_id = _u16(data, base + layout.participant_team_id_offset)
            driver_id = _u16(data, base + layout.participant_driver_id_offset)
        else:
            team_id = _u8(data, base + layout.participant_team_id_offset)
            driver_id = _u8(data, base + layout.participant_driver_id_offset)

        raw_name = data[base + layout.participant_name_offset: base + layout.participant_name_offset + 32]
        name = raw_name.split(b"\x00", 1)[0].decode("utf-8", errors="replace")

        livery = None
        if layout.participant_num_colours_offset >= 0:
            num_colours = _u8(data, base + layout.participant_num_colours_offset)
            if num_colours > 0:
                lo = base + layout.participant_livery_offset
                r, g, b = data[lo] / 255, data[lo + 1] / 255, data[lo + 2] / 255
                if r + g + b > 0.05:
                    livery = {"r": r, "g": g, "b": b}

        participants.append({
            "car_index": index,
            "name": name or f"CAR {index + 1}",
            "team_id": team_id,
            "driver_id": driver_id,
            "race_number": _u8(data, base + layout.participant_race_number_offset),
            "is_ai": _u8(data, base) == 1,
            "livery_color": livery,
        })
    return participants


# CarSetupData is byte-identical across every supported year (21-26) - the
# only struct that never changed, per the offsets already verified in the
# Swift decoder this was ported from.
CAR_SETUP_STRIDE = 50


def decode_car_setup(data: bytes, layout, car_index: int) -> dict:
    base = layout.header_size + car_index * CAR_SETUP_STRIDE
    return {
        "front_wing": _u8(data, base + 0),
        "rear_wing": _u8(data, base + 1),
        "on_throttle_diff": _u8(data, base + 2),
        "off_throttle_diff": _u8(data, base + 3),
        "front_camber": _f32(data, base + 4),
        "rear_camber": _f32(data, base + 8),
        "front_toe": _f32(data, base + 12),
        "rear_toe": _f32(data, base + 16),
        "front_suspension": _u8(data, base + 20),
        "rear_suspension": _u8(data, base + 21),
        "front_arb": _u8(data, base + 22),
        "rear_arb": _u8(data, base + 23),
        "front_ride_height": _u8(data, base + 24),
        "rear_ride_height": _u8(data, base + 25),
        "brake_pressure": _u8(data, base + 26),
        "brake_bias": _u8(data, base + 27),
        "tyre_pressures": {
            "rear_left": _f32(data, base + 29),
            "rear_right": _f32(data, base + 33),
            "front_left": _f32(data, base + 37),
            "front_right": _f32(data, base + 41),
        },
    }


def decode_car_telemetry(data: bytes, layout, car_index: int) -> dict:
    base = layout.header_size + car_index * layout.car_telemetry_stride
    tp = layout.car_telemetry_tyre_pressure_offset
    engine_temp = _u16(data, base + 38) if layout.car_telemetry_engine_temp_is_16bit else _u8(data, base + 38)
    return {
        "speed_kph": _u16(data, base + 0),
        "throttle": _f32(data, base + 2),
        "steer": _f32(data, base + 6),
        "brake": _f32(data, base + 10),
        "gear": _i8(data, base + 15),
        "engine_rpm": _u16(data, base + 16),
        "drs": _u8(data, base + 18) == 1,
        "engine_temperature": engine_temp,
        "tyre_pressures": {
            "rear_left": _f32(data, base + tp),
            "rear_right": _f32(data, base + tp + 4),
            "front_left": _f32(data, base + tp + 8),
            "front_right": _f32(data, base + tp + 12),
        },
        "tyre_surface_temperatures": {
            "rear_left": _u8(data, base + 30),
            "rear_right": _u8(data, base + 31),
            "front_left": _u8(data, base + 32),
            "front_right": _u8(data, base + 33),
        },
        "tyre_inner_temperatures": {
            "rear_left": _u8(data, base + 34),
            "rear_right": _u8(data, base + 35),
            "front_left": _u8(data, base + 36),
            "front_right": _u8(data, base + 37),
        },
        "brake_temperatures": {
            "rear_left": _u16(data, base + 22),
            "rear_right": _u16(data, base + 24),
            "front_left": _u16(data, base + 26),
            "front_right": _u16(data, base + 28),
        },
    }


def decode_car_status(data: bytes, layout, car_index: int) -> dict:
    base = layout.header_size + car_index * layout.car_status_stride
    return {
        "traction_control": _u8(data, base + 0),
        "front_brake_bias": _u8(data, base + 3),
        "fuel_remaining_laps": _f32(data, base + 13),
        "max_rpm": _u16(data, base + 17),
        "idle_rpm": _u16(data, base + 19),
        "visual_tyre_compound": _u8(data, base + 26),
        "tyres_age_laps": _u8(data, base + 27),
        "ers_store_energy": _f32(data, base + layout.car_status_ers_store_energy_offset),
        "ers_deploy_mode": _u8(data, base + layout.car_status_ers_deploy_mode_offset),
        "ers_harvested_this_lap_mguk": _f32(data, base + layout.car_status_ers_harvested_this_lap_mguk_offset),
        "ers_deployed_this_lap": _f32(data, base + layout.car_status_ers_deployed_this_lap_offset),
    }


def decode_car_damage(data: bytes, layout, car_index: int) -> dict:
    d = layout.car_damage
    base = layout.header_size + car_index * d.stride
    return {
        "tyres_wear": {
            "rear_left": _f32(data, base + 0),
            "rear_right": _f32(data, base + 4),
            "front_left": _f32(data, base + 8),
            "front_right": _f32(data, base + 12),
        },
        "front_left_wing_damage": _u8(data, base + d.front_left_wing),
        "front_right_wing_damage": _u8(data, base + d.front_right_wing),
        "rear_wing_damage": _u8(data, base + d.rear_wing),
        "floor_damage": _u8(data, base + d.floor),
        "diffuser_damage": _u8(data, base + d.diffuser),
        "gearbox_damage": _u8(data, base + d.gearbox),
        "engine_damage": _u8(data, base + d.engine),
        "engine_mguh_wear": _u8(data, base + d.mguh),
        "engine_es_wear": _u8(data, base + d.es),
        "engine_ce_wear": _u8(data, base + d.ce),
        "engine_ice_wear": _u8(data, base + d.ice),
        "engine_mguk_wear": _u8(data, base + d.mguk),
        "engine_tc_wear": _u8(data, base + d.tc),
    }
