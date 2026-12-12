# Proposal

## Why

The redesigned Week page shows what a Player has scored but not how: a visitor watching a live game has to open Sleeper to see the catches, yards and touchdowns behind a number, and nothing on the page says which numbers moved when the data refreshed. The owner's clean-up list (2026-12-11) asked for stat lines and a live Projection; the choices were settled on the "Live Week mockup" (2026-12-11 and 2026-12-12), and the git history of the Thursday game of week 14 showed that Sleeper's stats move during a game and agree with its points once the game is final.

## What Changes

On the Week page at `/next/`:

- **Stat lines.** Each starter, bench and taxi Player who has played shows his stat line under his name, in the live week and in finished weeks: only the stats that score in that league, only those with an amount other than 0, yardage bonuses left out. A defence's line carries its points allowed.
- **Live Projection.** A starter whose game is in progress shows "Proj" as his live Projection (points so far plus his pregame Projection times the share of his game left; a defence less its points-allowed credit) with its change from pregame. Every other row keeps the pregame Projection.
- **Change highlight.** When a refresh arrives while a visitor is on the page, each number that moved is highlighted for 4 seconds: green when it went up, red when it went down. A Player's points box fills solid; his stat line and the team scores change text colour. It covers Player points, stat lines, the team scores and totals, and the scores on the week's game cards. The first load and a switch between games highlight nothing. For a visitor who asked for reduced motion the highlight holds still, then returns in one step.
- **Win bar on an update.** The knot of the tug of war bar slides to its new place.
- **Live pill.** The game view's scoreboard carries a Live pill while a starter of either team is playing.
- **Data.** The hot run reads the current week's stats from Sleeper on every run (one more call), so stat lines refresh with the scores; when that call fails the bundle is still written, with the stats last stored. Week file rows gain the stat line; starter rows in progress gain the live Projection. Sleeper's points are shown as they are.

Not in this change: the classic Games page; the home page's live game board; a highlight on the live Projection, the win percentage, the clock or the win probability added bars; announcing changes to screen readers; any change to the Forecast's calculation or to a stored record.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `week-page`: the Projection under the score requirement changes (live Projection for a starter in progress); new requirements for the live Projection's change, the stat line, the scoreboard's Live pill, the change highlight (colours and length, refresh only, reduced motion, numbers left unhighlighted) and the win bar's move.
- `week-files`: new requirements that rows carry the stat line (scoring stats only, a defence's points allowed, the line agreeing with the points) and that a starter in progress carries his live Projection.
- `live-refresh`: new requirements that the hot run reads the week's stats and still writes its bundle when that read fails.

## Impact

- Code: `src/ffapp/hot.py` (stats fetch), `src/ffapp/games_export.py` (stat lines, live Projection), a small new module for the stat line rule; `site/next/week-game.js`, `week.js`, `week-util.js`, `week.css`.
- Data: `site/data/<league>/games/week_NN.json` rows gain `stats` and, for a starter in progress, `live_projected`; the live bundle grows by the same fields. No committed record changes: the hot run works on a scratch copy as before.
- Outside calls: one more request to Sleeper's stats address per hot run.
- Tests: unit tests in `tests/test_games_export.py`, `tests/test_hot.py` and a new `tests/test_stat_lines.py`; layout tests in `tests/layout/test_next_week.py`; fixtures in `tests/layout/game_states.py`; flash colours classified in `tests/test_colour_contrast.py`.
- Docs: `docs/next-site.md`, `docs/games-page-states.md`, `docs/refresh-modes.md`, `docs/simulation.md` (the live Projection beside the Forecast's own in-progress value) and their diagrams; `Calculations.txt` section 12 gains the live Projection shown on the page.
- Site text: the stat labels, the Live pill and the Projection's change, each with a copy ID.
