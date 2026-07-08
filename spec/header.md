# Packet header

Every UDP packet starts with a header. `m_packetFormat` (the first 2 bytes,
always) tells you the game year and therefore which of the two header
layouts below you're looking at - get this wrong and every offset after it
is wrong too.

## F1 21 / F1 22 - 24 bytes

No `gameYear` field, no `overallFrameIdentifier`. Everything from
`sessionTime` onward sits 5 bytes earlier than in later years.

| Offset | Size | Field |
|---|---|---|
| 0 | 2 | `m_packetFormat` (uint16) - `2021` or `2022` |
| 2 | 1 | `m_gameMajorVersion` |
| 3 | 1 | `m_gameMinorVersion` |
| 4 | 1 | `m_packetVersion` |
| 5 | 1 | `m_packetId` |
| 6 | 8 | `m_sessionUID` (uint64) |
| 14 | 4 | `m_sessionTime` (float) |
| 18 | 4 | `m_frameIdentifier` (uint32) |
| 22 | 1 | `m_playerCarIndex` |
| 23 | 1 | `m_secondaryPlayerCarIndex` (255 if none) |

Payload for the first packet-specific field starts at byte **24**.

## F1 23 / F1 24 / F1 25 / F1 26 - 29 bytes

| Offset | Size | Field |
|---|---|---|
| 0 | 2 | `m_packetFormat` (uint16) - `2023`/`2024`/`2025`/`2026` |
| 2 | 1 | `m_gameYear` |
| 3 | 1 | `m_gameMajorVersion` |
| 4 | 1 | `m_gameMinorVersion` |
| 5 | 1 | `m_packetVersion` |
| 6 | 1 | `m_packetId` |
| 7 | 8 | `m_sessionUID` (uint64) |
| 15 | 4 | `m_sessionTime` (float) |
| 19 | 4 | `m_frameIdentifier` (uint32) |
| 23 | 4 | `m_overallFrameIdentifier` (uint32) |
| 27 | 1 | `m_playerCarIndex` |
| 28 | 1 | `m_secondaryPlayerCarIndex` (255 if none) |

Payload for the first packet-specific field starts at byte **29**.

## packetId values (stable across every year)

| Value | Packet |
|---|---|
| 0 | Motion |
| 1 | Session |
| 2 | Lap Data |
| 3 | Event |
| 4 | Participants |
| 5 | Car Setups |
| 6 | Car Telemetry |
| 7 | Car Status |
| 8 | Final Classification |
| 9 | Lobby Info |
| 10 | Car Damage |
| 11 | Session History |
| 12 | Tyre Sets (F1 23+) |
| 13 | Motion Ex |
| 14 | Time Trial (F1 24+) |
| 15 | Lap Positions (F1 25+) |
| 16 | Car Telemetry 2 (F1 26+) |
