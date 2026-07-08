"""Per-year byte layouts for the F1 21-26 UDP telemetry protocol.

These numbers came out of a real iOS app (Northly F1) that has to decode
these packets correctly to be useful at all. F1 25/26 were checked against
the current official spec. F1 21-24 could not be checked the same way (no
live copies of those games, and the old Codemasters forum posts that used to
host the PDFs are gone/redirect now), so those offsets are reconstructed from
community reverse-engineered parsers on GitHub, cross-checked against each
other and against whatever fields are known to be stable across every year.
If you actually run one of these older games and something here is wrong,
please open an issue - that's exactly the kind of contribution this repo
exists for.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class LapLayout:
    stride: int
    last_lap_time_ms: int
    current_lap_time_ms: int
    sector1_time_ms: int
    sector1_time_min: int  # -1 = field doesn't exist this year
    sector2_time_ms: int
    sector2_time_min: int
    delta_to_front_ms: int
    delta_to_front_min: int
    delta_to_leader_ms: int
    delta_to_leader_min: int
    lap_distance: int
    car_position: int
    current_lap_num: int
    pit_status: int
    num_pit_stops: int
    sector: int
    penalties: int
    total_warnings: int
    corner_cutting_warnings: int
    unserved_drive_through: int
    unserved_stop_go: int
    result_status: int


# F1 21/22: sector times are flat uint16 ms, no delta-to-front/leader fields
# at all, and just one combined "warnings" byte (no corner-cutting split).
LAP_LEGACY_FLAT = LapLayout(
    stride=43,
    last_lap_time_ms=0, current_lap_time_ms=4,
    sector1_time_ms=8, sector1_time_min=-1,
    sector2_time_ms=10, sector2_time_min=-1,
    delta_to_front_ms=-1, delta_to_front_min=-1,
    delta_to_leader_ms=-1, delta_to_leader_min=-1,
    lap_distance=12,
    car_position=24, current_lap_num=25, pit_status=26, num_pit_stops=27,
    sector=28, penalties=30, total_warnings=31, corner_cutting_warnings=-1,
    unserved_drive_through=32, unserved_stop_go=33, result_status=36,
)

# F1 23: delta-to-front/leader exist now, but still flat ms (no minutes
# part yet). Warnings split into total + corner-cutting.
LAP_FLAT_DELTA = LapLayout(
    stride=50,
    last_lap_time_ms=0, current_lap_time_ms=4,
    sector1_time_ms=8, sector1_time_min=10,
    sector2_time_ms=11, sector2_time_min=13,
    delta_to_front_ms=14, delta_to_front_min=-1,
    delta_to_leader_ms=16, delta_to_leader_min=-1,
    lap_distance=18,
    car_position=30, current_lap_num=31, pit_status=32, num_pit_stops=33,
    sector=34, penalties=36, total_warnings=37, corner_cutting_warnings=38,
    unserved_drive_through=39, unserved_stop_go=40, result_status=43,
)

# F1 24/25/26: every sector/delta field is split into ms + minutes-overflow.
LAP_MODERN = LapLayout(
    stride=57,
    last_lap_time_ms=0, current_lap_time_ms=4,
    sector1_time_ms=8, sector1_time_min=10,
    sector2_time_ms=11, sector2_time_min=13,
    delta_to_front_ms=14, delta_to_front_min=16,
    delta_to_leader_ms=17, delta_to_leader_min=19,
    lap_distance=20,
    car_position=32, current_lap_num=33, pit_status=34, num_pit_stops=35,
    sector=36, penalties=38, total_warnings=39, corner_cutting_warnings=40,
    unserved_drive_through=41, unserved_stop_go=42, result_status=45,
)


@dataclass(frozen=True)
class CarDamageLayout:
    stride: int
    front_left_wing: int
    front_right_wing: int
    rear_wing: int
    floor: int
    diffuser: int
    gearbox: int
    engine: int
    mguh: int
    es: int
    ce: int
    ice: int
    mguk: int
    tc: int


# F1 21 predates m_ersFault, so gearbox/engine/wear all sit one byte earlier
# than every later year.
DAMAGE_LEGACY_NO_ERS_FAULT = CarDamageLayout(
    stride=39,
    front_left_wing=24, front_right_wing=25, rear_wing=26,
    floor=27, diffuser=28,
    gearbox=31, engine=32,
    mguh=33, es=34, ce=35, ice=36, mguk=37, tc=38,
)

# F1 22/23/24 share this layout.
DAMAGE_LEGACY_WITH_ERS_FAULT = CarDamageLayout(
    stride=42,
    front_left_wing=24, front_right_wing=25, rear_wing=26,
    floor=27, diffuser=28,
    gearbox=32, engine=33,
    mguh=34, es=35, ce=36, ice=37, mguk=38, tc=39,
)

# F1 25/26 inserted 4 extra bytes before the wing fields (higher-precision
# m_brakesDamage), shifting everything after it.
DAMAGE_MODERN = CarDamageLayout(
    stride=46,
    front_left_wing=28, front_right_wing=29, rear_wing=30,
    floor=31, diffuser=32,
    gearbox=36, engine=37,
    mguh=38, es=39, ce=40, ice=41, mguk=42, tc=43,
)


@dataclass(frozen=True)
class F1Layout:
    # 24 for F1 21/22 (no gameYear/overallFrameIdentifier in the header),
    # 29 from F1 23 onward. Also doubles as the payload start offset.
    header_size: int
    max_cars: int
    motion_stride: int
    motion_g_force_lat_offset: int
    participant_stride: int
    participant_name_offset: int
    participant_driver_id_offset: int
    participant_team_id_offset: int
    participant_race_number_offset: int
    participant_ids_are_16bit: bool
    participant_num_colours_offset: int  # -1 = no livery colour fields this year
    participant_livery_offset: int
    car_telemetry_stride: int
    car_telemetry_engine_temp_is_16bit: bool
    car_telemetry_tyre_pressure_offset: int
    car_status_stride: int
    car_status_ers_store_energy_offset: int
    car_status_ers_deploy_mode_offset: int
    car_status_ers_harvested_this_lap_mguk_offset: int
    car_status_ers_deployed_this_lap_offset: int
    car_damage: CarDamageLayout
    lap: LapLayout


F1_21 = F1Layout(
    header_size=24, max_cars=22,
    motion_stride=60, motion_g_force_lat_offset=36,
    participant_stride=56, participant_name_offset=7,
    participant_driver_id_offset=1, participant_team_id_offset=3,
    participant_race_number_offset=5, participant_ids_are_16bit=False,
    participant_num_colours_offset=-1, participant_livery_offset=-1,
    car_telemetry_stride=60, car_telemetry_engine_temp_is_16bit=True,
    car_telemetry_tyre_pressure_offset=40,
    car_status_stride=47, car_status_ers_store_energy_offset=29,
    car_status_ers_deploy_mode_offset=33,
    car_status_ers_harvested_this_lap_mguk_offset=34,
    car_status_ers_deployed_this_lap_offset=42,
    car_damage=DAMAGE_LEGACY_NO_ERS_FAULT, lap=LAP_LEGACY_FLAT,
)

F1_22 = F1Layout(
    header_size=24, max_cars=22,
    motion_stride=60, motion_g_force_lat_offset=36,
    participant_stride=56, participant_name_offset=7,
    participant_driver_id_offset=1, participant_team_id_offset=3,
    participant_race_number_offset=5, participant_ids_are_16bit=False,
    participant_num_colours_offset=-1, participant_livery_offset=-1,
    car_telemetry_stride=60, car_telemetry_engine_temp_is_16bit=True,
    car_telemetry_tyre_pressure_offset=40,
    car_status_stride=47, car_status_ers_store_energy_offset=29,
    car_status_ers_deploy_mode_offset=33,
    car_status_ers_harvested_this_lap_mguk_offset=34,
    car_status_ers_deployed_this_lap_offset=42,
    car_damage=DAMAGE_LEGACY_WITH_ERS_FAULT, lap=LAP_LEGACY_FLAT,
)

F1_23 = F1Layout(
    header_size=29, max_cars=22,
    motion_stride=60, motion_g_force_lat_offset=36,
    participant_stride=58, participant_name_offset=7,
    participant_driver_id_offset=1, participant_team_id_offset=3,
    participant_race_number_offset=5, participant_ids_are_16bit=False,
    participant_num_colours_offset=-1, participant_livery_offset=-1,
    car_telemetry_stride=60, car_telemetry_engine_temp_is_16bit=True,
    car_telemetry_tyre_pressure_offset=40,
    car_status_stride=55, car_status_ers_store_energy_offset=37,
    car_status_ers_deploy_mode_offset=41,
    car_status_ers_harvested_this_lap_mguk_offset=42,
    car_status_ers_deployed_this_lap_offset=50,
    car_damage=DAMAGE_LEGACY_WITH_ERS_FAULT, lap=LAP_FLAT_DELTA,
)

F1_24 = F1Layout(
    header_size=29, max_cars=22,
    motion_stride=60, motion_g_force_lat_offset=36,
    participant_stride=60, participant_name_offset=7,
    participant_driver_id_offset=1, participant_team_id_offset=3,
    participant_race_number_offset=5, participant_ids_are_16bit=False,
    participant_num_colours_offset=-1, participant_livery_offset=-1,
    car_telemetry_stride=60, car_telemetry_engine_temp_is_16bit=True,
    car_telemetry_tyre_pressure_offset=40,
    car_status_stride=55, car_status_ers_store_energy_offset=37,
    car_status_ers_deploy_mode_offset=41,
    car_status_ers_harvested_this_lap_mguk_offset=42,
    car_status_ers_deployed_this_lap_offset=50,
    car_damage=DAMAGE_LEGACY_WITH_ERS_FAULT, lap=LAP_MODERN,
)

F1_25 = F1Layout(
    header_size=29, max_cars=22,
    motion_stride=60, motion_g_force_lat_offset=36,
    participant_stride=57, participant_name_offset=7,
    participant_driver_id_offset=1, participant_team_id_offset=3,
    participant_race_number_offset=5, participant_ids_are_16bit=False,
    participant_num_colours_offset=44, participant_livery_offset=45,
    car_telemetry_stride=60, car_telemetry_engine_temp_is_16bit=True,
    car_telemetry_tyre_pressure_offset=40,
    car_status_stride=55, car_status_ers_store_energy_offset=37,
    car_status_ers_deploy_mode_offset=41,
    car_status_ers_harvested_this_lap_mguk_offset=42,
    car_status_ers_deployed_this_lap_offset=50,
    car_damage=DAMAGE_MODERN, lap=LAP_MODERN,
)

F1_26 = F1Layout(
    header_size=29, max_cars=24,
    motion_stride=54, motion_g_force_lat_offset=30,
    participant_stride=60, participant_name_offset=10,
    participant_driver_id_offset=1, participant_team_id_offset=5,
    participant_race_number_offset=8, participant_ids_are_16bit=True,
    participant_num_colours_offset=47, participant_livery_offset=48,
    car_telemetry_stride=59, car_telemetry_engine_temp_is_16bit=False,
    car_telemetry_tyre_pressure_offset=39,
    car_status_stride=59, car_status_ers_store_energy_offset=37,
    car_status_ers_deploy_mode_offset=41,
    car_status_ers_harvested_this_lap_mguk_offset=42,
    car_status_ers_deployed_this_lap_offset=54,
    car_damage=DAMAGE_MODERN, lap=LAP_MODERN,
)

LAYOUTS = {
    2021: F1_21,
    2022: F1_22,
    2023: F1_23,
    2024: F1_24,
    2025: F1_25,
    2026: F1_26,
}
