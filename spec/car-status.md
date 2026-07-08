# Car status

Traction control, fuel, tyre compound, ERS. The first chunk (traction
control through tyre age) is byte-identical from F1 21 through F1 26 -
these are the fields you can safely hardcode without checking the year.
What moves is everything ERS-related, because F1 23 inserted two new
`enginePower` floats before it.

| Offset | Size | Field | Stable across |
|---|---|---|---|
| 0 | 1 | `m_tractionControl` | 21-26 |
| 1 | 1 | `m_antiLockBrakes` | 21-26 |
| 2 | 1 | `m_fuelMix` | 21-26 |
| 3 | 1 | `m_frontBrakeBias` | 21-26 |
| 13 | 4 | `m_fuelRemainingLaps` (float) | 21-26 |
| 17 | 2 | `m_maxRPM` | 21-26 |
| 19 | 2 | `m_idleRPM` | 21-26 |
| 26 | 1 | `m_visualTyreCompound` | 21-26 |
| 27 | 1 | `m_tyresAgeLaps` | 21-26 |

## ERS fields - where they actually sit, per year

| Field | F1 21/22 | F1 23/24/25 | F1 26 |
|---|---|---|---|
| `m_ersStoreEnergy` (float) | 29 | 37 | 37 |
| `m_ersDeployMode` | 33 | 41 | 41 |
| `m_ersHarvestedThisLapMGUK` (float) | 34 | 42 | 42 |
| `m_ersDeployedThisLap` (float) | 42 | 50 | 54 |

F1 23 inserted `m_enginePowerICE` and `m_enginePowerMGUK` (4 bytes each) at
offset 29, pushing everything ERS-related 8 bytes later. F1 26 additionally
inserted `m_ersHarvestedThisLapMGUH` differently in the middle of the ERS
block, pushing just `m_ersDeployedThisLap` 4 bytes further than F1 23-25.

**Stride per year:** 47 (F1 21/22) · 55 (F1 23/24/25) · 59 (F1 26)
