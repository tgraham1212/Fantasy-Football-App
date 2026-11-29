# Tasks

## 1. What Each Game Is Worth (Backend)

- [x] 1.1 Add `game_stakes()` to `src/ffapp/simulate.py` (design.md, decision 1): per pairing of the first simulated regular-season week, the Playoff Forecast over the runs each side wins and loses, ties left out, `None` under 200 runs. Add `test_game_stakes` (weighted figures equal the Playoff Forecast within 0.001) and `test_game_stakes_small_side` to `tests/test_simulate.py`. Verify `python -X utf8 -m pytest tests/test_simulate.py` passes.
- [x] 1.2 Store `stakes` with each team row in `odds.simulate_as_of()` (`null` with no regular-season week left), and check the league export carries it. Add a check to `tests/test_export.py`. Verify `python -X utf8 -m pytest tests/test_odds.py tests/test_export.py` passes.
- [x] 1.3 Write `Calculations.txt` section 30 "What Each Game Is Worth" (method, the tie rule, the 200-run floor, the export shape) and add it to the contents. Update `docs/simulation.md` and redraw with `python -X utf8 tools/simulation_diagram.py`. Verify `python -X utf8 -m pytest tests/test_calculations_doc.py tests/test_feature_docs.py` passes.

## 2. Live From the NFL Scoreboard

- [x] 2.1 Add the `nfl` block to the current week's file in `src/ffapp/games_export.py` (decision 2). Add `test_current_week_carries_the_scoreboard` to `tests/test_games_export.py`, and note the block in `docs/games-page-states.md`. Verify `python -X utf8 -m pytest tests/test_games_export.py tests/test_feature_docs.py` passes.
- [x] 2.1a Add the 5-minute heartbeat to `content_hash` in `src/ffapp/hot.py` (design.md, decision 3; next-site 9.9.9.1.1), leaving out `fetched_at`. Add `test_unchanged_bundle_gets_a_heartbeat_every_five_minutes` to `tests/test_hot.py` and the rule to `docs/refresh-modes.md`. Verify `python -X utf8 -m pytest tests/test_hot.py` passes.
- [x] 2.2 Add `liveState()` to `site/next/timeline.js` (decision 3), use it for the timeline chip and for the Week title badge in `site/next/week.js` (current week only, "Updated 3:42 PM" when stale). Add `test_live_from_the_scoreboard` and `test_stale_scoreboard` (frozen clock) to `tests/layout/test_next_shell.py`, and update `test_timeline_chips` and `test_live_badge` (`tests/layout/test_next_week.py`) for the new rule. Verify `python -X utf8 -m pytest tests/layout/test_next_shell.py tests/layout/test_next_week.py` passes.

## 3. Shared Movement Chart

- [x] 3.1 Move the movement chart from `site/next/week-recap.js` into `site/next/movement.js` as `movementChart()` (decision 6), with the dots-only preseason form and the Final and Semis columns. Make `week-recap.js` import it (`?v=__BUILD__`). Verify `python -X utf8 -m pytest tests/layout/test_next_week_final.py` passes unchanged.

## 4. Home Page

- [x] 4.1 Replace the placeholder in `site/next/index.html` with the title and the six section slots (decision 5). Write `site/next/home.js`: load the current week file, the latest recap, `records.json` and, in the preseason, `preseason.json`. Pick the state (decision 4), draw through `onShell`, and redraw in place on updates, keeping the scroll position.
- [x] 4.2 Write the game board: R3-Home game cards (closest first, linking to the Week game), the live movement panel with its Season link, and the recap card last (2.14, 2.14.2, 2.14.3, 2.14.6, 2.14.6.1).
- [x] 4.3 Write `site/next/home-watch.js` (decision 7: league records and season bests for the best Player game, the team score and each position, from week 4, up to 3, place in history and bar) and the watch band. Cover the rules with the record watch layout tests in 6.2.
- [x] 4.4 Write `site/next/home-text.js`: bubble and swings storylines, Most at stake and the bubble teams' next games, the recap card's "Plus…" line, card and title words, all with copy IDs from NX-212 (decision 8).
- [x] 4.5 Write the before-kickoff layout: recap card first, matchup cards with Forecast win probability and the "Playoffs X% with a win, Y% with a loss" line, last week's movement, the two look-ahead storylines (2.14.1, 2.14.2.1, 2.14.5.1).
- [x] 4.6 Write the preseason (grade cards, draft link, dots-only chart), playoffs (games by round, Title movement with Final and Semis, eliminated Managers dropped) and off-season (gold champion card, final recap card, the season's league records) states (2.14.7 to 2.14.9).
- [x] 4.7 Write `site/next/home.css`: the grid areas per state at 1000 px and wider, 700 to 999 px and below 700 px (H1), 48 px touch targets, colours only from tokens. Verify `python -X utf8 -m pytest tests/test_colour_contrast.py` passes, adding any new token pair.

## 5. Copy

- [x] 5.1 Run `python -X utf8 -m ffapp site-copy`, then `python -X utf8 -m pytest tests/test_site_copy.py tests/test_nomenclature.py`. Ask the owner before any `--apply`. Revert any week 12 log entries a local build appended to `data/games`.

## 6. Tests

- [x] 6.1 Add the views `next-home-board`, `next-home-ahead`, `next-home-preseason`, `next-home-playoffs` and `next-home-offseason`, and the controls "next home game cards", "next home open week" and "next home recap link" to `tests/layout/controls.py`. Verify `python -X utf8 -m pytest tests/layout/test_layout.py -k next-home` passes.
- [x] 6.2 Write `tests/layout/test_next_home.py` (decision 10) with:
  - `test_game_board`;
  - `test_layout_follows_the_week`;
  - `test_game_cards`;
  - `test_matchup_cards_with_stakes`;
  - `test_movement_chart`;
  - `test_record_watch`;
  - `test_records_watched`;
  - `test_storylines`;
  - `test_look_ahead_storylines`;
  - `test_last_recap_card`;
  - `test_preseason`;
  - `test_playoffs`;
  - `test_off_season`;
  - `test_layout_by_width` (1280, 768 and 390 px, no sideways scroll at 360 px);
  - `test_live_bundle_redraws_in_place`.

  Verify `python -X utf8 -m pytest tests/layout/test_next_home.py` passes.

## 7. Docs and Requirements

- [x] 7.1 Update `docs/next-site.md`: a Home section (states, sections, data), the Live rule, `movement.js`. Register `site/next/home.js`, `home-watch.js`, `home-text.js` and `movement.js` for it in `tests/test_feature_docs.py`, and redraw with `python -X utf8 tools/next_site_diagram.py`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.
- [x] 7.2 Add the dated reviews to `openspec/inspection-checklist.md`:
  - a new review for `home-page` (2.14 and children);
  - a redone review for `next-site` (9.9.7 changed; 9.9.9 to 9.9.9.2 added);
  - a redone review for `week-page` (2.12.4.1 changed);
  - a redone review for `playoff-odds-simulation` (1.1.9.4 and 1.1.9.4.1 added).

  Re-inspect any row whose linked requirement gains a child (1.1.9, 2.13.3, 2.13.3.4, 2.13.4, 2.12.6, 5.3, 9.9). Run `python -X utf8 tools/requirements_impact.py 2.12.4.1` and `9.9.7` before editing them. Redraw with `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.

## 8. Full Check

- [x] 8.1 Run the unit suite and all eight layout shards. All must pass, with any timeout rerun alone, before the commit is offered.

## Workflow Follow-Up

- Commit and push when the owner asks, after a fetch and rebase.
- Watch the deploy, then archive with spec sync when the owner asks.
- Update the roadmap page after each step.
- Roadmap carry-over: the old site keeps its own live note until the cutover.
