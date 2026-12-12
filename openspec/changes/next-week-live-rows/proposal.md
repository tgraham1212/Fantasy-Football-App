# Proposal

## Why

The owner's clean-up list (2026-12-11) says the live game view on the redesigned Week page is hard to read: a Player who is playing looks almost the same as one who has finished, the game clock that the classic page shows is missing, the win bar's blue and red say nothing about who is who, the win probability added bars are slivers (most starters move a game by a few points on a scale of 40), and once both starting lineups are finished the score chart collapses to two spikes. The choices were settled on a mockup with week 13's data (2026-12-11).

## What Changes

On the Week page at `/next/`, in live and finished weeks alike:

- The win bar becomes a tug of war: the two Managers' colours meeting at the win probability, a knot where they meet, a mark at 50%, and each Manager's name and percentage at the ends. On the game view and on the week's game cards.
- Win probability added shows as a taller bar reaching full length at 15 points either way (was 40), with the number beside the centre line on the side opposite the bar.
- In a live week, a Player whose game is in progress carries a tag with a pulsing dot and the quarter and clock; a Player whose game is over carries a "Final" tag. Starters, bench and taxi. The dot holds still for a visitor who asked for reduced motion. A finished week shows no tags.
- A score is shaded green while the Player is playing and neutral once he has finished; a Player yet to play shows a dash. Starters, bench and taxi.
- The pregame Projection sits under every score, in one place and one style in every state. Bench and taxi rows show points and Projection together (today: one or the other).
- Once both starting lineups are finished, the chart shows the kickoff score ranges in place of the two spikes.
- On that chart in every state, each Forecast is a dashed line and each final score a solid line, in the Manager's colour with the Manager's name and the value on it.
- Data: the pre-kickoff baseline keeps each game's kickoff score ranges and the live week file carries them; a bench row of a Player who is playing carries his game clock.

Not in this change: the classic Games page; stat lines and the live Projection with its change from pregame (a later change, with new data from Sleeper); the same line style on other score charts (the design pass).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `week-page`: the win probability added bar requirement changes (scale, number placement); the benches requirement changes (points and Projection together); new requirements for the tug of war bar, the playing tag and its pulse, the Final tag, score shading, the Projection under the score, the chart once starters finish, and the Forecast and final lines.
- `week-files`: new requirement that a bench row carries the game clock.
- `win-probability-added`: new requirement that the pre-kickoff baseline keeps the kickoff score ranges.
- `games-page`: new requirement that the live week file carries each game's kickoff score ranges.

## Impact

- Code: `site/next/week-game.js`, `week.js`, `week-util.js`, `week.css`, `tokens.css` (one new token, the green wash); `src/ffapp/games.py` (`live_baseline`), `src/ffapp/games_export.py` (kickoff ranges, bench clock).
- Data: `data/games-derived/` baselines gain the ranges (rebuilt, not committed); `site/data/<league>/games/week_NN.json` of the live week gains `kickoff_hist` and bench `clock`. No stored record changes.
- Tests: layout tests for each new requirement in `tests/layout/test_next_week.py`, the fixture week in `tests/layout/game_states.py` (bench clocks, kickoff ranges), unit tests in `tests/test_wpa.py` and `tests/test_games_export.py`, the new token in `tests/test_colour_contrast.py`.
- Docs: `docs/next-site.md`, `docs/simulation.md`, `docs/games-page-states.md` and their diagrams.
- Site text: the "Final" tag, the bar's end labels, the chart's legend and labels, each with a copy ID.
- No calculation changes: `Calculations.txt` is checked for the bar's scale and left as it is if it does not name it.
