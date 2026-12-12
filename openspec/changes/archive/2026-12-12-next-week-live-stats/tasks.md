# Tasks

## 1. Stat Line Rule

- [x] 1.1 Add `src/ffapp/stat_lines.py`: a stat record and a league's scoring in, ordered `[key, amount]` pairs out (scoring value and amount other than 0, no `bonus_*` keys, no precomputed totals, one fixed order); add `tests/test_stat_lines.py::test_line_holds_scoring_stats_only` with the receiver, bonus and kicker scenarios (2.11.6); verify it passes
- [x] 1.2 Replace a defence's `pts_allow_*` bracket keys with one `pts_allow` item holding the raw number, 0 included, when the league scores a bracket; add `test_defence_line_carries_points_allowed` (2.11.6.1); verify it passes
- [x] 1.3 Add the function that scores a line (the `pts_allow` item through its bracket) plus the record's bonuses; add `test_final_lines_agree_with_the_points` on a fixture (2.11.6.2); verify it passes
- [x] 1.4 Run the agreement check over every stored 2026 week of both leagues with a scratchpad script (rostered Players whose game is final, line plus bonuses against the matchup points, 0.05); record in the change's `notes.md` the Players checked, the count that agree and each one that does not; report any disagreement to the owner before starting section 4

## 2. Week File Rows

- [x] 2.1 In `src/ffapp/games_export.py`, read the week's stored stats once per week and set `stats` on every starter and bench-group row whose status is in progress or final, live and finished weeks; add `tests/test_games_export.py::test_rows_carry_the_stat_line`, including a Player yet to play carrying none (2.11.6); verify it passes
- [x] 2.2 Set `live_projected` on a starter row in progress from its `Starter` (points so far plus the share left times the pregame Projection, a defence's less its credit, rounded to 0.01); add `test_starter_in_progress_carries_the_live_projection` with the half time, defence and finished scenarios (2.11.7); verify it passes
- [x] 2.3 Build the site locally (`python -m ffapp build`); verify finished week 13 and week 14 carry `stats` on played rows in both leagues; revert any `data/games` file the build touched

## 3. Hot Run

- [x] 3.1 Record the current hot run's duration and bundle size (bytes) in `notes.md` from the last three runs of the hot workflow
- [x] 3.2 In `src/ffapp/hot.py`, fetch and upsert the current week's stats on the scratch store after the matchups; add `tests/test_hot.py::test_hot_run_reads_the_weeks_stats` (5.2.5); verify it passes and that `test_hot.py`'s check that the data folder is unchanged still passes (5.2.1)
- [x] 3.3 Catch a stats failure or an empty answer, add a line to the run's notes and carry on; add `test_hot_run_survives_a_stats_failure` (5.2.5.1); verify it passes
- [x] 3.4 Build a bundle locally with `python -m ffapp hot --out <scratchpad file>`; verify its week file rows carry `stats`; record the new bundle size in `notes.md` and compare with the KV value limit named in `docs/refresh-modes.md`
- [x] 3.5 Run the unit suite; verify it passes and report the minutes

## 4. Fixtures

- [x] 4.1 In `tests/layout/game_states.py`, give played rows a `stats` list (a quarterback, a running back, a receiver, a kicker, a defence with 0 allowed) and starter rows in progress a `live_projected`; add a helper that returns a later copy of a live payload with chosen points, stat lines, scores and win probability changed, for the update tests; verify the existing tests in `tests/layout/test_next_week.py` still pass with `python -X utf8 tools/layout_run.py --changed`

## 5. Stat Lines and Projection on the Page

- [x] 5.1 In `site/next/week-game.js`, draw the stat line under the name for starters, bench and taxi from `stats`, each key through a label with its own copy ID, an unknown key by its name, amounts whole or to one decimal; style it in `week.css`; add `tests/layout/test_next_week.py::test_stat_line_under_the_name` (live, finished week, Player yet to play) (2.12.2.9); verify it passes
- [x] 5.2 Show `live_projected` as the Projection of a starter in progress; update `test_projection_under_every_score` to the four scenarios of 2.12.2.7; verify it passes and `test_ruled_out_player_shows_out` still passes (2.12.2.3, listed by `tools/requirements_impact.py 2.12.2.7`)
- [x] 5.3 Show the change from the pregame Projection with an up or down mark, hidden text for the mark and a copy ID, stacked under the Projection at phone widths; add `test_live_projection_shows_its_change` (2.12.2.7.1); verify it passes
- [x] 5.4 Add the Live pill to the scoreboard while the page is Live and a starter of the game is in progress; add `test_scoreboard_live_pill` (starter playing, starters finished, stale scoreboard) (2.12.2.10); verify it passes
- [x] 5.5 Verify the text fit, overlap and name standard tests of the Week page pass at 360, 390, 414, 440, 768, 1000 and 1280 px with the stat lines and the stacked Projection

## 6. Change Highlight

- [x] 6.1 In `site/next/week.js`, keep the last drawn payload's Player points and team scores by game, and on a redraw with a newer payload of the same league and week mark each changed points box, team score, total and game card score with `fl-up` or `fl-down`; mark a stat line only with its points
- [x] 6.2 Add the highlight animations to `week.css` (4 seconds in one variable, solid fill for points boxes, text colour for stat lines and team scores, `steps(1, end)` under reduced motion); classify the fills and text colours in `tests/test_colour_contrast.py`; verify `tests/test_colour_contrast.py` passes
- [x] 6.3 Add `test_changed_numbers_are_highlighted`: the catch, the defence, another game's card, the stat line with its points (2.12.4.3, 2.12.4.3.1), and the clock and live Projection changing with no highlight (2.12.4.3.4); verify it passes
- [x] 6.4 Add `test_no_highlight_without_an_update` (first load, step to the next game, league switch) (2.12.4.3.2); verify it passes
- [x] 6.5 Add `test_highlight_holds_still_for_reduced_motion` (the computed timing function and the colour mid-way) (2.12.4.3.3); verify it passes
- [x] 6.6 Move the tug of war bar from its old value to the new one over 0.7 seconds after an update, at once under reduced motion; add `test_win_bar_moves_on_an_update` (2.12.8.1); verify it passes and `test_win_bar_is_a_tug_of_war` and `test_live_bundle_redraws_in_place` still pass

## 7. Site Text, Docs and Specs

- [x] 7.1 Run `python -m ffapp site-copy`; verify the new IDs are listed and no edit is pending (ask the owner before any `--apply`)
- [x] 7.2 Update `docs/next-site.md` (stat lines, live Projection, change highlight, Live pill), `docs/games-page-states.md` (`stats`, `live_projected`), `docs/refresh-modes.md` (the hot run's stats read and its failure path) and `docs/simulation.md` (the live Projection beside the Forecast's in-progress mean), and redraw their diagrams; verify `tests/test_feature_docs.py` passes
- [x] 7.3 Add the live Projection shown on the page to `Calculations.txt` section 12, with the note that the Forecast's mean also adds the error pool's mean miss; verify `tests/test_calculations_doc.py` passes
- [x] 7.4 Redo the reviews of `week-page`, `week-files` and `live-refresh` in `openspec/inspection-checklist.md` (2.12.2.7 changed: note the impact check and its listed requirement 2.12.2.3) and redraw `tools/requirements_diagram.py`; verify `tests/test_requirements.py` passes
- [x] 7.5 Confirm no new control was added (stat lines, the pill and the highlight are not interactive); if one was, register it in `tests/layout/controls.py`

## 8. Whole Check

- [x] 8.1 Run the unit suite and the whole layout check with `python -X utf8 tools/layout_run.py`, the two whole-site accessibility tests included; verify both pass and report the minutes of each to the owner, with a proposal if the layout check passes 24 minutes
- [x] 8.2 Build the site locally, open a finished week and the current week at 390 and 1280 px, and compare with the mockup (stat lines, Projection with change, pill); play a changed payload through the page and watch the highlight in both motion settings; revert any `data/games` file the build touched; list what differs for the owner
- [ ] 8.3 After the deploy, in the next live window: stat lines moving with the scores, the live Projection and its change, green and red highlights on a refresh, the bar's move, the Live pill, and the hot run's duration against the figure from 3.1
