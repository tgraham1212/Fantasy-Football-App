# Tasks

## 1. Data: Kickoff Ranges and Bench Clock

- [x] 1.1 In `src/ffapp/games.py`, keep each game's `hist` in `live_baseline`; add `tests/test_wpa.py::test_live_baseline_keeps_the_kickoff_ranges` (2.9.5.2); verify it passes and the other tests in `tests/test_wpa.py` still pass
- [x] 1.2 In `src/ffapp/games_export.py`, write `kickoff_hist` on each game of the live week from the baseline, in the game's team order; add `tests/test_games_export.py::test_live_week_carries_the_kickoff_ranges`, including a week that has not started carrying none (2.2.3); verify it passes
- [x] 1.3 In `bench_of`, set `clock` on a bench row whose Player is in progress; add `tests/test_games_export.py::test_bench_rows_carry_the_game_clock` (2.11.5); verify it passes
- [x] 1.4 Confirm the hot run's live bundle is built through the same export; build one locally and verify it carries `kickoff_hist` and a bench `clock`, or record in the change's `notes.md` what else had to change
- [x] 1.5 Run the unit suite; verify it passes and report the minutes

## 2. Fixtures

- [x] 2.1 In `tests/layout/game_states.py`, give the live cards a clock on bench rows in progress and a `kickoff_hist` on every card; verify the existing tests in `tests/layout/test_next_week.py` and `tests/layout/test_games_page.py` still pass with `python -X utf8 tools/layout_run.py --changed`

## 3. Win Bar

- [x] 3.1 Add the tug of war bar helper to `site/next/week-util.js` and its styles to `site/next/week.css`; use it in the scoreboard (`week-game.js`) and the game cards (`week.js`); end labels get copy IDs
- [x] 3.2 Add `tests/layout/test_next_week.py::test_win_bar_is_a_tug_of_war` (segment widths and colours, knot position, 50% mark, end labels, card and game view, a finished week at its kickoff value) (2.12.8); update `test_card_parts` for the new bar; verify both pass

## 4. Win Probability Added Bars

- [x] 4.1 In `week-game.js`, set the scale to 15 points and place the number inside the track against the centre line on the side opposite the bar; taller bar in `week.css`; keep the key in the panel head
- [x] 4.2 Update `test_wpa_bars_share_one_scale` to the new scenarios (+6, −15, +22, number side) (2.12.2.1.1); verify it passes at desktop and phone widths

## 5. Tags, Shading and Projection

- [x] 5.1 Add `--live-wash` to `site/next/tokens.css` in OKLCH and classify it in `tests/test_colour_contrast.py` (`--ink` and `--live` on it at 4.5:1); verify `tests/test_colour_contrast.py` passes
- [x] 5.2 In `week-game.js`, add the status function and the playing tag (dot, quarter and clock) for starters, bench and taxi; the tag's accessible text gets a copy ID; add `test_playing_tag_shows_the_clock` (2.12.2.4); verify it passes
- [x] 5.3 Add the pulse and its reduced-motion rule in `week.css`; add `test_playing_dot_pulses_unless_reduced_motion` (2.12.2.4.1); verify it passes
- [x] 5.4 Add the "Final" tag for a live week, off in a finished week, with a copy ID; add `test_final_tag_in_a_live_week_only` (2.12.2.5); verify it passes
- [x] 5.5 Shade scores by status (green, neutral, dash) for starters, bench and taxi; add `test_scores_shaded_by_game_status` (2.12.2.6); verify it passes
- [x] 5.6 Put the Projection under every score in one element, bench and taxi showing points and Projection together, "Out" unchanged; add `test_projection_under_every_score` (2.12.2.7); update `test_benches_side_by_side`, `test_lineups_side_by_side` and `test_ruled_out_player_shows_out` where the markup moved (2.12.2.2, 2.12.2.3); verify all pass
- [x] 5.7 Verify the text fit, overlap and name standard tests of the Week page pass at 360, 390, 414, 440, 768, 1000 and 1280 px with the new rows

## 6. Chart

- [x] 6.1 In `drawRanges`, draw `kickoff_hist` when the state is O1, O2 or O3, with the finished-game title, falling back to `hist`; add `test_chart_shows_kickoff_ranges_once_starters_finish` (2.12.2.8); verify it passes
- [x] 6.2 Draw each Forecast as a dashed line and each settled or final score as a solid line in the Manager's colour, labelled with name and value, labels kept apart; legend and labels get copy IDs; update the chart's accessible label; add `test_chart_lines_dashed_forecast_solid_final` for before kickoff, in progress, O1 and a finished week (2.12.2.8.1); verify it passes

## 7. Site Text, Docs and Specs

- [x] 7.1 Run `python -m ffapp site-copy`; verify the new IDs are listed and no edit is pending (ask the owner before any `--apply`)
- [x] 7.2 Update `docs/next-site.md` (the game view's rows, the win bar, the chart, the note on alike Manager colours), `docs/simulation.md` (the baseline keeps the ranges) and `docs/games-page-states.md` (`kickoff_hist`, bench clock), and redraw their diagrams; verify `tests/test_feature_docs.py` passes
- [x] 7.3 Check `Calculations.txt` for the bar's scale of 40 and the baseline's contents; update the section if either is named; verify `tests/test_calculations_doc.py` passes
- [x] 7.4 Re-date the reviews of `week-page`, `week-files`, `win-probability-added` and `games-page` in `openspec/inspection-checklist.md` and redraw `tools/requirements_diagram.py`; verify `tests/test_requirements.py` passes
- [x] 7.5 Confirm no new control was added (the tags and bars are not interactive); if one was, register it in `tests/layout/controls.py`

## 8. Whole Check

- [x] 8.1 Run the unit suite and the whole layout check with `python -X utf8 tools/layout_run.py`, the two whole-site accessibility tests included; verify both pass and report the minutes of each to the owner, with a proposal if the layout check passes 24 minutes
- [x] 8.2 Build the site locally (`python -m ffapp build`), open a finished week and the current week at 390 and 1280 px, and compare with the mockup; revert any `data/games` file the build touched; list what differs for the owner
- [ ] 8.3 After the deploy, in the next live window: a playing tag with the clock and a pulsing dot, a shaded score, the tug of war bar, and the kickoff ranges once a game is Unofficial
