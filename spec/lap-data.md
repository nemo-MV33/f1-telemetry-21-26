# Lap data

The one struct that changed the most across these six years. Three
generations:

## F1 21 / F1 22 - 43-byte stride, flat sector times, no delta fields

Sector times are a plain `uint16` millisecond value - no minutes-overflow
field, so a sector over 65.5s would wrap (never happens in practice).
There's no delta-to-car-in-front or delta-to-leader field at all yet, and
warnings are a single combined byte (no corner-cutting split).

| Offset | Size | Field |
|---|---|---|
| 0 | 4 | `m_lastLapTimeInMS` |
| 4 | 4 | `m_currentLapTimeInMS` |
| 8 | 2 | `m_sector1TimeInMS` |
| 10 | 2 | `m_sector2TimeInMS` |
| 12 | 4 | `m_lapDistance` (float) |
| 24 | 1 | `m_carPosition` |
| 25 | 1 | `m_currentLapNum` |
| 26 | 1 | `m_pitStatus` |
| 27 | 1 | `m_numPitStops` |
| 28 | 1 | `m_sector` |
| 30 | 1 | `m_penalties` |
| 31 | 1 | `m_warnings` (combined total, no corner-cutting split) |
| 32 | 1 | `m_numUnservedDriveThroughPens` |
| 33 | 1 | `m_numUnservedStopGoPens` |
| 36 | 1 | `m_resultStatus` |

Stride: **43 bytes** per car.

## F1 23 - 50-byte stride, delta fields added but still flat ms

Sector times now split into ms + minutes-overflow. Delta-to-front/leader
exist for the first time, but as flat ms (no minutes part). Warnings split
into `totalWarnings` + `cornerCuttingWarnings`.

| Offset | Size | Field |
|---|---|---|
| 0 | 4 | `m_lastLapTimeInMS` |
| 4 | 4 | `m_currentLapTimeInMS` |
| 8 | 2 | `m_sector1TimeMSPart` |
| 10 | 1 | `m_sector1TimeMinutesPart` |
| 11 | 2 | `m_sector2TimeMSPart` |
| 13 | 1 | `m_sector2TimeMinutesPart` |
| 14 | 2 | `m_deltaToCarInFrontInMS` (flat, no minutes part) |
| 16 | 2 | `m_deltaToRaceLeaderInMS` (flat, no minutes part) |
| 18 | 4 | `m_lapDistance` (float) |
| 30 | 1 | `m_carPosition` |
| 31 | 1 | `m_currentLapNum` |
| 32 | 1 | `m_pitStatus` |
| 33 | 1 | `m_numPitStops` |
| 34 | 1 | `m_sector` |
| 36 | 1 | `m_penalties` |
| 37 | 1 | `m_totalWarnings` |
| 38 | 1 | `m_cornerCuttingWarnings` |
| 39 | 1 | `m_numUnservedDriveThroughPens` |
| 40 | 1 | `m_numUnservedStopGoPens` |
| 43 | 1 | `m_resultStatus` |

Stride: **50 bytes** per car.

Note: a couple of sources online quote this struct's total size as 53 bytes.
The field-by-field layout above sums to 50 - trust the sum, not the quoted
total (see the confidence note in `README.md`).

## F1 24 / F1 25 / F1 26 - 57-byte stride, everything split ms+minutes

Every one of sector1/sector2/delta-front/delta-leader is now ms + minutes
part. This is the layout you'll find documented (correctly) in the current
official spec, and it's identical across all three of these years.

| Offset | Size | Field |
|---|---|---|
| 0 | 4 | `m_lastLapTimeInMS` |
| 4 | 4 | `m_currentLapTimeInMS` |
| 8 | 2 | `m_sector1TimeMSPart` |
| 10 | 1 | `m_sector1TimeMinutesPart` |
| 11 | 2 | `m_sector2TimeMSPart` |
| 13 | 1 | `m_sector2TimeMinutesPart` |
| 14 | 2 | `m_deltaToCarInFrontMSPart` |
| 16 | 1 | `m_deltaToCarInFrontMinutesPart` |
| 17 | 2 | `m_deltaToRaceLeaderMSPart` |
| 19 | 1 | `m_deltaToRaceLeaderMinutesPart` |
| 20 | 4 | `m_lapDistance` (float) |
| 32 | 1 | `m_carPosition` |
| 33 | 1 | `m_currentLapNum` |
| 34 | 1 | `m_pitStatus` |
| 35 | 1 | `m_numPitStops` |
| 36 | 1 | `m_sector` |
| 38 | 1 | `m_penalties` |
| 39 | 1 | `m_totalWarnings` |
| 40 | 1 | `m_cornerCuttingWarnings` |
| 41 | 1 | `m_numUnservedDriveThroughPens` |
| 42 | 1 | `m_numUnservedStopGoPens` |
| 45 | 1 | `m_resultStatus` |
| 52 | 4 | `m_speedTrapFastestSpeed` (float, F1 24+) |
| 56 | 1 | `m_speedTrapFastestLap` (F1 24+) |

Stride: **57 bytes** per car.
