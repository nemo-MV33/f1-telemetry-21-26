# Car damage

Wing/floor/engine wear. Field *order* is stable from F1 21 through F1 24
(wing → floor → diffuser → sidepod → drs-fault → [ers-fault] → gearbox →
engine → wear breakdown), but F1 21 predates `m_ersFault`, so everything
from gearbox onward sits one byte earlier than F1 22-24. F1 25/26 then
inserted 4 extra bytes near the front (see below), shifting the whole wing
block later.

## F1 21 - no `m_ersFault`

| Offset | Field |
|---|---|
| 24 | `m_frontLeftWingDamage` |
| 25 | `m_frontRightWingDamage` |
| 26 | `m_rearWingDamage` |
| 27 | `m_floorDamage` |
| 28 | `m_diffuserDamage` |
| 29 | `m_sidepodDamage` |
| 30 | `m_drsFault` |
| 31 | `m_gearBoxDamage` |
| 32 | `m_engineDamage` |
| 33 | `m_engineMGUHWear` |
| 34 | `m_engineESWear` |
| 35 | `m_engineCEWear` |
| 36 | `m_engineICEWear` |
| 37 | `m_engineMGUKWear` |
| 38 | `m_engineTCWear` |

Stride: **39 bytes**. No `m_engineBlown`/`m_engineSeized` trailer either.

## F1 22 / F1 23 / F1 24 - adds `m_ersFault`, `m_engineBlown`, `m_engineSeized`

Identical to F1 21 above except everything from gearbox onward is one byte
later (because of the new `m_ersFault` at offset 31), plus two trailer
fields:

| Offset | Field |
|---|---|
| 24-30 | same as F1 21 |
| 31 | `m_ersFault` (new) |
| 32 | `m_gearBoxDamage` |
| 33 | `m_engineDamage` |
| 34 | `m_engineMGUHWear` |
| 35 | `m_engineESWear` |
| 36 | `m_engineCEWear` |
| 37 | `m_engineICEWear` |
| 38 | `m_engineMGUKWear` |
| 39 | `m_engineTCWear` |
| 40 | `m_engineBlown` |
| 41 | `m_engineSeized` |

Stride: **42 bytes**.

## F1 25 / F1 26 - wing block shifts to offset 28

Before the wing fields, `m_tyresWear` (16 bytes) and `m_tyresDamage` (4
bytes) are unchanged, but `m_brakesDamage` grows from `uint8[4]` (4 bytes)
to a higher-precision `uint16[4]` (8 bytes) - 4 bytes more than F1 21-24 -
which pushes the wing block from offset 24 to offset 28 and everything after
it by the same 4 bytes.

| Offset | Field |
|---|---|
| 28 | `m_frontLeftWingDamage` |
| 29 | `m_frontRightWingDamage` |
| 30 | `m_rearWingDamage` |
| 31 | `m_floorDamage` |
| 32 | `m_diffuserDamage` |
| 33-35 | sidepod / drs-fault / ers-fault |
| 36 | `m_gearBoxDamage` |
| 37 | `m_engineDamage` |
| 38 | `m_engineMGUHWear` |
| 39 | `m_engineESWear` |
| 40 | `m_engineCEWear` |
| 41 | `m_engineICEWear` |
| 42 | `m_engineMGUKWear` |
| 43 | `m_engineTCWear` |

Stride: **46 bytes**.
