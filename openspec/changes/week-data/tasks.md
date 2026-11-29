# Tasks

## 1. Views Rebuilt When a Week Closes

- [x] 1.1 Add `tests/test_games.py::test_live_views_are_rebuilt_once_the_week_is_final`. A finished week whose stored views have an Actual source `live` gets new views on the next `update_games` run, and its Actual view is no longer `live`. Verify it fails before the fix.
- [x] 1.2 In `update_games`, also rebuild a finished week's views when any stored view's Actual source is `live` (design.md, decision 1). Verify 1.1 passes and `python -X utf8 -m pytest tests/test_games.py tests/test_views.py` passes.
- [x] 1.3 Add `tests/test_wpa.py::test_finished_week_actual_view_has_every_starters_wpa` (2.9.6.1). After the rebuild, every starter with a score in the Actual view of a once-live week has a `wpa`. Verify it passes.
- [x] 1.4 Run `python -X utf8 -m ffapp build` locally. Check that week 11 of both leagues now has `wpa` on every starter in `site/data/<league>/games/week_11.json` (the coverage script from the proposal finding: 92 of 92 rows, not 9). Record the counts in `notes.md`.

## 2. Roster Groups Recorded

- [x] 2.1 Add `"groups"` to `GAME_RECORD_KEYS` in `src/ffapp/store.py`, and update the store layout comment. Verify `python -X utf8 -m pytest tests/test_store_tiers.py` passes.
- [x] 2.2 In `update_games`, write `groups` for the current week from `data.rosters` (`reserve` as `ir`, `taxi`), only when it differs, and never for a finished week (decision 2). Add these tests to `tests/test_games.py`:
  - `test_current_week_records_roster_groups`;
  - `test_final_week_keeps_its_roster_groups`;
  - a check in the existing `test_unchanged_run_adds_no_entry` that a re-run leaves the file unchanged.

  Verify they pass.
- [x] 2.3 Write `tools/backfill_roster_groups.py` (decision 4). It reads `git log` for each league's 2026 `rosters.json` and picks the last commit before each finished week's last kickoff plus 12 hours, if the history had begun by then. It writes `groups` into weeks that have none and prints each week as filled or left without a record. Add a unit test with a fake commit list for the commit choice. Run the tool, and record its output in `notes.md`: expected week 11 filled, weeks 1 to 10 left without a record.

## 3. Bench Groups Exported

- [x] 3.1 In `games_export`, add `bench` and `ir_known` to each team (decision 3). Rows carry `group`, points and status by week state. They are sorted by group, then points, and include only the groups the league's settings allow. For weeks with no record, current taxi Players who were on that roster that week are in the taxi group. Add these tests to `tests/test_games_export.py`:
  - `test_week_file_lists_bench_groups`;
  - `test_bench_rows_follow_the_week_state`;
  - `test_groups_come_from_the_week_record`;
  - `test_week_without_groups_marks_ir_unknown`;
  - `test_current_taxi_players_fill_earlier_weeks`;
  - `test_redraft_has_no_taxi_group`.

  Verify `python -X utf8 -m pytest tests/test_games_export.py` passes.
- [x] 3.2 Check that the current site ignores the new fields: `python -X utf8 -m pytest tests/layout/test_layout.py -k games` passes, and the Games tab shows no change apart from the complete win probability added.

## 4. Docs and Requirements

- [x] 4.1 Update the docs and redraw their diagrams:
  - `docs/simulation.md`: views rebuilt at close, and the roster groups record;
  - `docs/games-page-states.md`: the `bench` list and `ir_known`.

  Verify `python -X utf8 -m pytest tests/test_feature_docs.py tests/test_storage_tiers.py` passes. If the storage-tier test reads 6.1's list from the docs, add "roster groups" there too.
- [x] 4.2 Run `python -X utf8 tools/requirements_impact.py` for 2.6, 2.7.3, 2.9.6 and 6.1. Re-inspect linked rows in `openspec/inspection-checklist.md`, notably 2.1.12, which now holds for weeks that were live.
- [x] 4.3 Redo the dated standard reviews of `game-predictions`, `win-probability-added` and `data-storage-tiers`, and add the first review of `week-files`. Register any new spec file where `tests/test_requirements.py` needs it. Redraw with `python -X utf8 tools/requirements_diagram.py`. Verify that `python -X utf8 -m pytest tests/test_requirements.py` passes and `openspec validate week-data` succeeds.
- [x] 4.4 Run the full non-browser suite: `python -X utf8 -m pytest --ignore=tests/layout`. Verify exit code 0.

## Workflow Follow-up

- Commit and push when the owner asks (fetch and rebase first), with the backfilled week 10 and 11 records.
- After the first cold run, confirm on the live site that week 11 shows win probability added for every starter, and that the current week's game file committed its `groups`.
- Then: the phone wireframe for Week, then `next-week-live`.
