# Design

## Context

See proposal.md for the motivation. The mockup the owner chose from is the private artifact "Live Week mockup" (2026-12-11). The facts that shape the approach:

- `site/next/week-game.js` draws the game view for live and finished weeks through one path (`renderGame`), so a finished week takes the new style without its own code.
- Every starter row of the week file already carries `status`, `points`, `clock`, `projected`, `kickoff`, `wpa` and `out`. The page ignores `clock` today. Bench rows carry `status`, `points`, `projected`, `kickoff` and `out`, and no clock.
- The win bar is one CSS class (`.winbar`) used in two places: the game view's scoreboard (`week-game.js`) and the game cards (`week.js`).
- On phones the win probability added bar sits inside the Player's cell; on desktop it has its own column. Both are drawn by `wpaBar()`.
- `games.live_baseline` builds a provisional Forecast of record on every refresh of the live week (`record_from_log`), whose games hold `hist` (the kickoff ranges), and keeps only the margin and the lineups. The baseline is stored in `data/games-derived/`, which is rebuilt and not committed.
- A finished week's `game.hist` is already the ranges of the Forecast of record; a live week's `game.hist` is the live ranges.
- Card states O1, O2 and O3 (`starters_done`, `starters_done_bench_playing`, `all_done`) are the states with both starting lineups finished.
- The green `--live` token is "used for nothing else" than Live; the shade and the tag are Live marks, so they stay inside that rule.

## Goals / Non-Goals

**Goals:**
- A visitor tells playing, finished and yet to play apart at a glance, for starters, bench and taxi.
- The win bar says which Manager is which.
- The chart stays informative once the scores are settled.
- Finished weeks look the same as live ones.

**Non-Goals:**
- Stat lines and the live Projection with its change (change B: new data from Sleeper on each refresh).
- The classic Games page.
- The dashed and solid line style on other score charts (Home, the recap): the design pass.
- Any change to a calculation or a stored record.

## Decisions

1. **One win bar helper.** A function in `week-util.js` returns the tug of war bar's HTML (two segments, knot, 50% mark, end labels) from the two teams and the probability; the scoreboard and the cards both call it. Alternative: restyle `.winbar` in CSS alone; rejected, because the knot, the mark and the labels need elements, and two copies would drift.
2. **Manager colours from the existing tokens.** The segments use `var(--mgr-<slot>)` through `teamColour()`, grey for a former Manager. Two Managers can hold alike colours (9.9.5 allows it), so the names and percentages at the ends carry the meaning and the knot marks the meeting point in `--ink`. No contrast rule is added between the two segments.
3. **Bar scale as one constant.** `WPA_FULL` moves from 0.4 to 0.15. A swing beyond it fills the bar and the number carries the size. The number is an element inside the track, placed against the centre line on the empty side, so it works in the desktop column and inside the phone cell without two layouts.
4. **Status drives three things from one function.** A small `statusOf(row, ctx)` in `week-game.js` returns `playing`, `final`, `ahead` or `out`; the tag, the shade and the dash all read it, for starters and bench alike. A finished week returns `final` with tags turned off by `ctx.kind`.
5. **One new colour token.** `--live-wash` (the `--live` hue at low lightness) for the playing shade and the tag's fill, defined in OKLCH in `tokens.css` and classified in `tests/test_colour_contrast.py`: `--ink` on it at 4.5:1 or better for the score, `--live` on it at 4.5:1 or better for the tag text. The finished shade is the existing `--raised`.
6. **Pulse in CSS.** One keyframe animation of 1 second on the dot, switched off under `prefers-reduced-motion: reduce` beside the shell's existing rule. The test reads the computed animation in both settings.
7. **Projection line in one element.** `Proj 19.4` under the score for every row; the kickoff time stays under the name; "Out" (2.12.2.3) replaces the Projection as today. The live value and its change arrive in change B in the same element.
8. **Kickoff ranges through the baseline.** `live_baseline` keeps `hist` per game; `games_export` writes it to the live week's games as `kickoff_hist`, turned to the game's team order as the views' ranges are. The page draws `kickoff_hist` when the state is O1, O2 or O3 and falls back to `hist` when the field is absent (an older file or bundle). Alternative: compute the ranges in the page from the margin; rejected, the page has no noise model.
9. **Lines on the chart.** `drawRanges` draws one dashed rule per Forecast and, when scores are settled or final, one solid rule per score, both in the Manager's colour, each labelled with the name and value by a Plot text mark. Labels that would overlap (two scores within a few points) are placed one above the other. The second team's dashed area outline is dropped: dashes now mean Forecast only.
10. **Bench clock from the same source as starters.** `bench_of` in `games_export.py` sets `clock` with `live.clock_label` for a Player in progress.
11. **Fixtures before pages.** `tests/layout/game_states.py` gains bench clocks and `kickoff_hist` on its live cards first, so each layout test is written against a known card.

## Risks / Trade-offs

- **Row height on phones.** A tag, a Projection line and the bar add height at 360 px. → The text fit and overlap tests run at every tested width; the tag wraps under the name before it squeezes the score.
- **Two alike Manager colours on one bar.** → Names and percentages at the ends, the knot, and the 50% mark; noted in `docs/next-site.md`.
- **The live bundle path.** The hot run builds the same week file content as the deployed refresh. → A task checks that a live bundle carries `kickoff_hist` and the bench clock, and the page's fallback covers a bundle built before the deploy.
- **Layout check time.** Ten new layout tests in three browsers add to a run that last took 23.0 minutes against a target of 20. → Report the minutes; if it passes 24, propose 7 shards to the owner.
- **Scale change reads as a data change.** Bars get longer for the same numbers. → The numbers are unchanged and shown beside each bar.

## Migration Plan

Deploy as one push. The first refresh after it rebuilds the baseline with ranges; until then the page falls back to the live ranges. Nothing stored needs converting. Rollback is a revert of the commit.

## Open Questions

None. The first live check is the next Sunday window after the deploy.
