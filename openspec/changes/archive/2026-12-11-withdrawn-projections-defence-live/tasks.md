# Tasks

## 1. Withdrawn Projections in the Store

- [x] 1.1 In `src/ffapp/projections.py`, make `upsert_week` mark a stored Projection `withdrawn_at` (refresh time, UTC) when the incoming row has no points total, keep its stat line, and write the file; add `tests/test_projections.py::test_row_without_a_total_marks_the_stored_projection` (6.3.6); verify it passes and the existing upsert tests still pass
- [x] 1.2 Clear the mark when a row with a total arrives, whether or not its values changed; add `test_total_returned_again_clears_the_mark` (6.3.6.2); verify it passes
- [x] 1.3 In `src/ffapp/scoring.py`, make `record_points` return 0 for a marked record; add `tests/test_scoring.py::test_withdrawn_projection_counts_as_zero`, including the lineup pick of the scenario (6.3.6.1); verify it passes
- [x] 1.4 List every reader of a stored Projection's `stats` in `src/ffapp` that does not go through `record_points`; route each through it or apply the same check; record the list in the change's `notes.md`; verify with a search that none is left
- [x] 1.5 In `src/ffapp/stats.py`, clear the mark for a Player with a game played when the week's stats are stored; add `tests/test_projections.py::test_mark_cleared_for_a_player_who_played` (6.3.6.3); verify it passes
- [x] 1.6 Update `Calculations.txt` section 2 (the withdrawn mark, the count of 0, the two ways it clears, the measurement of 2026-12-11); verify `tests/test_calculations_doc.py` passes

## 2. Forecast of Record

- [x] 2.1 In `src/ffapp/games.py`, count a starter whose Projection is marked as 0 in `record_from_log` and in `record_wpa`; add `tests/test_games.py::test_record_counts_a_withdrawn_starter_as_zero` (2.5.4); verify it passes and `tests/test_wpa.py` still passes

## 3. Defence's Points-Allowed Credit

- [x] 3.1 In `src/ffapp/scoring.py`, add the function that returns the points-allowed credit for an opponent score from the league's `pts_allow_*` settings, a missing value counting as 0; unit test every bracket edge (0, 1, 6, 7, 13, 14, 20, 21, 27, 28, 34, 35) and a league with other values; verify the tests pass
- [x] 3.2 Add `credit` to `Starter` (`src/ffapp/lineup.py`) and set it in `live.live_lineup` for a defence in progress from the opponent's score in the stored schedule; add a test in `tests/test_live.py`; verify it passes and a final or not-kicked-off defence has credit 0
- [x] 3.3 In `src/ffapp/simulate.py`, use `projected - credit` in the time-left term; add `tests/test_live_scoring.py::test_defence_credit_at_kickoff_and_half_time` with the spec's numbers (1.1.12.5.2); verify it passes and `test_defaults_reproduce_the_pre_live_formula_exactly` still passes
- [x] 3.4 In `src/ffapp/games.py`, carry the credit into `live_wpa`; add `tests/test_wpa.py::test_defence_at_kickoff_adds_nothing` (2.9.3.1); verify it passes
- [x] 3.5 Update `Calculations.txt` sections 12 and 13 (formula, the credit's source, the scoreboard-score assumption, the week 13 measurement); verify `tests/test_calculations_doc.py` passes
- [x] 3.6 Update `docs/simulation.md` for groups 1 to 3 and redraw its diagram; verify `tests/test_feature_docs.py` passes

## 4. "Out" on the Pages

- [x] 4.1 In `src/ffapp/games_export.py`, add `out: true` to starter and bench rows whose Projection is marked; add `tests/test_games_export.py::test_rows_carry_the_out_mark` (2.11.4); verify it passes
- [x] 4.2 In `site/next/week-game.js` and its text file, show "Out" in place of the Projection for a marked row before kickoff (starters, bench, taxi), with a copy ID; add a state with a marked starter and bench Player to the Week page's test states and `tests/layout/test_next_week.py::test_ruled_out_player_shows_out` (2.12.2.3); verify it passes and the Week page text fit tests pass with that state
- [x] 4.3 In `site/games.js`, show "Out" in the points column for a marked row before kickoff, with a copy ID; add `tests/layout/test_games_page.py::test_ruled_out_player_shows_out` (2.1.16.4); verify it passes
- [x] 4.4 Run `python -m ffapp site-copy`; verify the new IDs are listed and no edit is pending
- [x] 4.5 Update `docs/games-page-states.md` and the feature doc registered for `site/next/week-game.js`, and redraw their diagrams; verify `tests/test_feature_docs.py` passes

## 5. Correct 2026 Weeks 10 to 14

- [x] 5.1 Copy the current `data/projections/2026`, `data/games/*/2026` and `data/replacement/*/2026.json` to the scratchpad as the "before" set; verify the copies exist
- [x] 5.2 Run the refresh locally; verify marks exist on weeks 10 to 14 only, that the count of marked Players who did not play matches the explore's measurement within the week's new cases, and that no marked Player has a game played
- [x] 5.3 Rebuild the Forecasts of record for weeks 10 to 13 and the 2026 replacement levels; verify the rebuilt files load and the unit suite passes
- [x] 5.4 Write the before and after comparison to a spreadsheet-ready file: each changed game's win probability, each changed starter's win probability added, each position's replacement value, the ten largest WAR moves, and whether any noise pool or calibration figure moved; give the owner the file and a summary, and wait for the owner's approval before committing the data

## 6. Specs and Whole Check

- [x] 6.1 Run `python -X utf8 tools/requirements_impact.py` for 2.5, 2.9.3, 1.1.12.5, 6.3.4 and 2.11; note any requirement the change affects that the deltas do not cover; verify none is left open
- [x] 6.2 Redo the dated standard reviews in `openspec/inspection-checklist.md` for the seven specs the change edits and redraw the requirements diagrams; verify `tests/test_requirements.py` passes
- [x] 6.3 Run the unit suite; verify it passes
- [x] 6.4 Run `python -X utf8 tools/layout_run.py --changed` while building, then the whole check before the push; report each run's minutes to the owner; verify every test passes, including the two whole-site accessibility tests

## Workflow Follow-Up

- Commit and push when the owner asks (fetch and rebase first; rerun `tests/test_requirements.py` after the commit).
- Watch the next live window (Sunday 2026-12-13): a defence's win probability added at kickoff and a ruled-out starter reading "Out".
- Archive with spec sync after the owner confirms the deploy.
