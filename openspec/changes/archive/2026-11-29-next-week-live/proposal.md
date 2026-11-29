# Proposal

## Why

The Week tab at `/next/` is still a placeholder pointing to the current site. It is the page Managers open most while games are on, and the backend it needs is now in place:
- `week-data` gave each week file every starter's win probability added and a bench list with IR and taxi groups.
- `next-foundation` gave the shell, timeline, stepper, tokens and chart style.

This change builds the page from the agreed boards:
- desktop: R4-Week (live) and R4-WeekStates (states);
- phone: PH-Week W1 (list, then a game page, with both lineups side by side), which the owner picked on 2026-11-29.

## What Changes

- **Week page for the current and later weeks.** Built at desktop and phone widths and kept up to date by the live bundle, as the current Games page is.
- **Game list, closest game first.** Each card shows:
  - both Managers in their colours, with points so far (or projected scores before kickoff);
  - one dot per starter, filled once he has played;
  - the projected final;
  - a win bar with the win probability;
  - the biggest swing so far (the starter with the largest win probability added).

  Cards re-sort as games tighten.
- **Game view.**
  - Scoreboard: both teams, record, Playoff Forecast, score, projected final, Players to play, win probability.
  - Both lineups side by side, slot by slot, with each starter's points, Projection, kickoff or playing mark, and win probability added bar.
  - Both benches side by side, by group (Bench open; IR and Taxi folded), with week points or Projections. A week without an IR record says IR is unknown.
  - The range of likely final scores, drawn with the shared chart style.
  - Each team's lineup choices.
- **Layout by width.**
  - At 1000 px and wider, the list and the open game sit side by side.
  - Below 1000 px, the list is one page and a game is its own page, with "All games" back and arrows to the previous and next game.
  - The open game is in the address (`?week=12&game=3-8`), so a link opens the same game and the browser Back button works.
- **Page and game states.**
  - Live badge on the title while games are on.
  - Game chips: Bench playing, Unofficial, Bench to play, next kickoff when paused.
  - Upcoming weeks show Forecast win chances, projected scores and ranges, with no dots.
  - A quiet line gives the time of the last update.
  - Playoff weeks group their games under Playoffs, Toilet bowl and Consolation, with bye cards.
- **Finished weeks** show the same list (results, closest first, Upset tag) and game view, without the recap. The recap, Forecast movement chart and season grid come in `next-week-final`, after `recap-engine`.

## Capabilities

### New Capabilities
- `week-page`: the Week tab at `/next/`: the game list, the game view, layout by width, the states, and live updates. New requirements under 2.12.

### Modified Capabilities
None. The Week page's views and controls join the layout check registry under the existing `layout-checks` rules, so no requirement text changes.

### Requirements This Redesign Replaces (recorded, not changed here)
The current Games page keeps its `games-page` requirements while the old site is live. They are retired with that spec at `next-cutover`. The Week page departs from these:
- **2.1.5 Key players and 2.1.5.1 Full Lineup control:** replaced by full lineups side by side, with no toggle.
- **2.1.13 Model and Actual views:** the Week page shows the lineups Managers set. The Model view and its data stay in the week files, but no page shows them. Lineup choices (2.1.14) remain as a chip.
- **2.1.12.1 Win probability added note:** replaced by the bar legend, per the rule that charts explain themselves.
- **2.1.1.1 Week list and 2.1.1.2 Week arrows:** replaced by the timeline and stepper (9.9.7).

## Impact

- **New files:**
  - `site/next/week.js`: data, list, routing and live updates;
  - `site/next/week-game.js`: the game view;
  - `site/next/week.css`.
- **Changed files:**
  - `site/next/week.html`: the placeholder is replaced.
  - `site/next/charts.js`: a score-range helper, only if Plot needs one.
- **Tests:**
  - `tests/layout/test_next_week.py`, on the built data and on a states fixture derived from `tests/layout/game_states.py`;
  - views and controls in `tests/layout/controls.py`;
  - copy IDs (NX-45 and on) and `site-copy.txt`.
- **Docs:** `docs/next-site.md` gains a Week section, and `tools/next_site_diagram.py` redraws.
- **Backend:** none. Every field comes from the week files and the league export.
- **Current site:** unchanged.
- **Context budget:**
  - files read: about 45k tokens (`shell.js`, `timeline.js`, `charts.js`, `shell.css`, the R4-Week board, one week file, `game_states.py`, `controls.py` around the next views, the `next-site` and `week-files` specs);
  - files written: about 40k.
  - `site/games.js` (577 lines) is read only for its chip rules.
