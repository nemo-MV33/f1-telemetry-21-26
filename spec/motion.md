# Motion

World position, velocity, orientation, g-force. This one barely changed -
identical from F1 21 through F1 25, and F1 26 is the only outlier.

## F1 21-25 - 60 bytes per car

| Offset | Size | Field |
|---|---|---|
| 0 | 4 | `m_worldPositionX` (float) |
| 4 | 4 | `m_worldPositionY` (float) |
| 8 | 4 | `m_worldPositionZ` (float) |
| 12 | 4 | `m_worldVelocityX` (float) |
| 16 | 4 | `m_worldVelocityY` (float) |
| 20 | 4 | `m_worldVelocityZ` (float) |
| 24 | 6 | `m_worldForwardDir` (3x int16, normalised) |
| 30 | 6 | `m_worldRightDir` (3x int16, normalised) |
| 36 | 4 | `m_gForceLateral` (float) |
| 40 | 4 | `m_gForceLongitudinal` (float) |
| 44 | 4 | `m_gForceVertical` (float) |
| 48 | 4 | `m_yaw` (float, radians) |
| 52 | 4 | `m_pitch` (float, radians) |
| 56 | 4 | `m_roll` (float, radians) |

## F1 26 - 54 bytes per car

Dropped `m_worldRightDir` entirely (6 bytes) - it's derivable from
`m_worldForwardDir` and `m_roll`, apparently not worth the wire cost
anymore. Everything after it shifts 6 bytes earlier:

| Offset | Size | Field |
|---|---|---|
| 0-23 | 24 | same as above (position, velocity) |
| 24 | 6 | `m_worldForwardDir` |
| 30 | 4 | `m_gForceLateral` (float) — **not 36, this is the field to get right** |
| 34 | 4 | `m_gForceLongitudinal` (float) |
| 38 | 4 | `m_gForceVertical` (float) |
| 42 | 4 | `m_yaw` (float) |
| 46 | 4 | `m_pitch` (float) |
| 50 | 4 | `m_roll` (float) |

Reading g-force at the F1 25 offset (36) against an F1 26 payload spills
into the next car's slot - this is the one bug worth specifically testing
for if you're implementing this from scratch.
