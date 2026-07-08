# Participants

Driver name, team, and race number for every car in the session. The core
fields (`aiControlled`, `driverId`, `teamId`, `raceNumber`, `name`) sit at
the same offsets from F1 21 all the way to F1 25 - only F1 26 moved them
(wider ids for the 24-car grid). What changes across years is what gets
appended at the end.

| Offset | Size | Field | Since |
|---|---|---|---|
| 0 | 1 | `m_aiControlled` | 21 |
| 1 | 1 | `m_driverId` | 21 |
| 2 | 1 | `m_networkId` | 21 |
| 3 | 1 | `m_teamId` | 21 |
| 4 | 1 | `m_myTeam` | 21 |
| 5 | 1 | `m_raceNumber` | 21 |
| 6 | 1 | `m_nationality` | 21 |
| 7 | 32/48 | `m_name` (null-terminated, UTF-8) | 21 |
| 55 | 1 | `m_yourTelemetry` | 21 |
| 56 | 1 | `m_showOnlineNames` | 23 |
| 57 | 1/2 | `m_techLevel` (uint16, F1 24+) or `m_platform` (F1 23) | 23/24 |
| 59 | 1 | `m_platform` (F1 24) | 24 |

**Stride per year:** 56 (F1 21/22) · 58 (F1 23) · 60 (F1 24) · 57 (F1 25) · 60 (F1 26, wider ids)

F1 25 is the odd one out at 57 bytes despite coming after F1 24's 60-byte
struct - F1 25 dropped the trailing platform/tech-level fields this repo
doesn't decode anyway, but *added* two livery-colour fields before them (see
below). Net result: smaller than F1 24, still bigger than F1 21-23.

## Livery colour - F1 25/26 only

F1 21 through 24 have no per-car custom livery colour in the participants
struct at all. Don't read past the struct's real end trying to find one -
you'll get garbage bytes that happen to look like a colour.

| Offset (F1 25) | Offset (F1 26) | Field |
|---|---|---|
| 44 | 47 | `m_numColours` |
| 45 | 48 | `m_liveryColours[0]` (3 bytes: R, G, B, 0-255 each) |

A colour is only meaningful when `m_numColours > 0`.

## 16-bit ids - F1 26 only

F1 26's 24-car grid needs wider ids: `m_teamId` and `m_driverId` become
`uint16` instead of `uint8`, at offsets 5 and 1 respectively (name moves to
offset 10 to make room). Every earlier year uses `uint8` ids at offsets 3
and 1.
