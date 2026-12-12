# Proposal

## Why

Two faults in the live week's numbers, found from the owner's clean-up list (2026-12-11) and confirmed in the stored records:

1. **A ruled-out Player keeps an old Projection.** When a Player is ruled out, Sleeper keeps his row and removes the points total. The store skips a row without a total and keeps the last total it had. Denzel Boston (week 12, Out, no game) still holds 8.4 points. In 2026 weeks 10 to 14, 343 stored Projections had been withdrawn; 325 of those Players did not play. Twelve lineup slots in the two leagues held such a Player, and 26 replacement-level picks were such Players.
2. **A defence jumps at kickoff.** Both leagues credit a defence 10 points for 0 points allowed, so it has 10 points at kickoff. The live formula adds the whole Projection on top. In dynasty week 13 the twelve starting defences showed a mean win probability added of +10.6 percentage points at kickoff (largest +13.3) against a median finished-starter swing of 4.6; the team's live Forecast is high by the same 10 points.

## What Changes

- The Projections refresh marks a stored Projection as withdrawn, with the time, when Sleeper returns the Player's row without a points total.
- A withdrawn Projection counts as 0 projected points everywhere a Projection is read: lineups, Forecasts, the Forecast of record, win probability added and replacement-level picks. The last total is kept in the record.
- The mark is cleared when Sleeper returns a total again, or when the Player records a game that week (18 of the 343 played).
- 2026 weeks 10 to 14 are corrected by the same rule; the Forecasts of record, win probability added and replacement levels for the finished weeks are rebuilt, and the size of the shift is reported to the owner before the commit. Earlier weeks stay as they are: Sleeper's answers for them match the store, so no evidence exists.
- The game view on the redesigned Week page and the classic Games page shows "Out" in place of the Projection for a Player whose Projection is withdrawn and whose game has not kicked off, starters, bench and taxi alike.
- A defence in progress has the points-allowed credit now on the board taken out of the time-left term: expected final = points so far + share left × (Projection − credit). The credit is read from the league's stored scoring settings (all seven points-allowed values), for the opponent's score so far. This applies to the live Forecast and to win probability added.
- `Calculations.txt` sections 2, 12 and 13 are updated.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `player-projections`: new requirements for the withdrawn mark, its count of 0, and the two ways it is cleared.
- `live-scoring`: new requirement for a defence's points-allowed credit in the in-progress score.
- `win-probability-added`: new requirement that a defence in progress is measured from that projected final.
- `game-predictions`: new requirement that a withdrawn starter counts as 0 in the Forecast of record.
- `week-files`: new requirement that starter and bench rows carry an out mark.
- `week-page`: new requirement that the game view shows "Out" in place of the Projection.
- `games-page`: new requirement that a Player row shows "Out" in place of the Projection.

## Impact

- Code: `src/ffapp/projections.py`, `stats.py`, `scoring.py`, `lineup.py`, `live.py`, `simulate.py`, `games.py`, `games_export.py`, `schedule.py` (read only: the live score); `site/next/week-game.js` and its text file, `site/games.js`.
- Data: `data/projections/2026/week_10.json` to `week_14.json` gain marks; `data/games/<league>/2026/week_10.json` to `week_13.json` records and `data/replacement/<league>/2026.json` are rebuilt; WAR and the figures that read replacement levels shift slightly (measured in the change).
- Docs: `Calculations.txt` (2, 12, 13), `docs/simulation.md`, `docs/games-page-states.md`, the Week page's feature doc, and their diagrams.
- Tests: unit tests for each new requirement; layout tests for "Out" on both pages; the whole layout check before the push.
- Site text: one new word on each page, each with a copy ID.
