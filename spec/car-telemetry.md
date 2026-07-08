# Car telemetry

Speed, throttle, brake, gears, RPM, tyre/brake temps. Identical across F1
21-25 - again, F1 26 is the only one that changed anything.

## F1 21-25 - 60 bytes per car

| Offset | Size | Field |
|---|---|---|
| 0 | 2 | `m_speed` (uint16, km/h) |
| 2 | 4 | `m_throttle` (float, 0-1) |
| 6 | 4 | `m_steer` (float, -1 to 1) |
| 10 | 4 | `m_brake` (float, 0-1) |
| 14 | 1 | `m_clutch` |
| 15 | 1 | `m_gear` (int8, -1 = reverse) |
| 16 | 2 | `m_engineRPM` |
| 18 | 1 | `m_drs` |
| 19 | 1 | `m_revLightsPercent` |
| 22 | 8 | `m_brakesTemperature` (4x uint16) |
| 30 | 4 | `m_tyresSurfaceTemperature` (4x uint8) |
| 34 | 4 | `m_tyresInnerTemperature` (4x uint8) |
| 38 | 2 | `m_engineTemperature` (uint16) |
| 40 | 16 | `m_tyresPressure` (4x float) |
| 56 | 4 | `m_surfaceType` (4x uint8) |

## F1 26 - 59 bytes per car

`m_engineTemperature` shrinks from `uint16` to `uint8` (1 byte instead of
2), shifting `m_tyresPressure` and everything after it one byte earlier:

| Offset | Field |
|---|---|
| 38 | `m_engineTemperature` (uint8, **not** uint16) |
| 39 | `m_tyresPressure` (4x float, one byte earlier than F1 25) |
| 55 | `m_surfaceType` |

Everything before offset 38 is unchanged from F1 21-25.
