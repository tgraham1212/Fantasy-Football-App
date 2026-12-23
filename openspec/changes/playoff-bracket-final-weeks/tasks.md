# Tasks

## 1. The Played Bracket in One Place

- [x] 1.1 Write failing tests first in `tests/test_bracket.py`: `played_bracket()` gives each Sleeper bracket game with teams set its key (`winners-r1-m1`), round, match, place and a seed per roster ID; round 1 is seeds 4 v 5 (match 1) and 6 v 3 (match 2); each bracket's byes are seeds 1 and 2; nothing reads `w` or `l`. Use a small synthetic league plus the stored 2026 dynasty and redraft brackets. Verify: the tests fail before 1.2.
- [x] 1.2 Add `played_bracket(rules, winners_entries, losers_entries, seed_order)` to `src/ffapp/bracket.py` (design decision 3): no imports from `odds.py` or `standings.py`. Verify: the 1.1 tests pass.
- [x] 1.3 Change `season_bracket()` in `src/ffapp/schedule_strength.py` to build its games and byes from `played_bracket()`, adding only the points and winner it reads from the matchups. Verify: `tests/test_schedule_strength.py::test_season_bracket` passes unchanged, and `site/data/<league>/schedule.json` from `python -m ffapp build` matches its copy from before the change (compare with a saved copy; `generated_at` aside).
- [x] 1.4 `Calculations.txt` section 8 (Playoff bracket): add the played bracket (seeds from the final regular-season order of section 7, round, match and place from Sleeper's bracket, byes for seeds 1 and 2, the winner never read). Update `docs/strength-of-schedule.md` step 4 to name `played_bracket()` and redraw with `python -X utf8 tools/strength_of_schedule_diagram.py`. Verify: `tests/test_calculations_doc.py` and `tests/test_feature_docs.py` pass.

## 2. Finished Playoff Weeks Keep Their Bracket

- [x] 2.1 Write failing tests in `tests/test_games_export.py`: `test_final_playoff_week_keeps_its_bracket` (2.2.4: a final playoff week's games carry the bracket key, round, match, place and seeds in the game's own team order; a 5th place game carries place 5; the final carries place 1) and `test_final_first_playoff_week_lists_the_byes` (2.2.4.1: the first playoff week lists seeds 1 and 2 of the championship bracket, and of the toilet bowl in a toilet-bowl league only). Cover both leagues' rules: a consolation league and a toilet-bowl league. Verify: both fail before 2.2.
- [x] 2.2 In `games_export()`, for a final week at or after `playoff_week_start`, match each record game to `played_bracket()` by round and roster pair and write its bracket fields and key; add the byes to the first playoff week; leave an unmatched game as it is and log a warning (design decisions 1, 2 and 4). Lineup views stay looked up by pair. Verify: the 2.1 tests pass, and the rest of `tests/test_games_export.py` passes.
- [x] 2.3 Add a recap test: the week 17 recap built from an exported final week (not a hand-built one) holds the champion finding (2.13.1.7). Verify: it fails with the export as it was before 2.2 (check by stashing 2.2) and passes after.
- [x] 2.4 Check real data: run `python -m ffapp build`, then confirm `site/data/dynasty/games/week_15.json` and the redraft file hold `winners-r1-m1` and `winners-r1-m2` with seeds 4, 5 and 6, 3, and byes for seeds 1 and 2 (redraft also for the toilet bowl). Revert `data/games` and `data/odds` afterwards (`git checkout -- data/games data/odds`). Verify: the printed fields, pasted into the change's notes for the review.
- [x] 2.5 Update `docs/games-page-states.md`: the bracket fields and byes of finished playoff weeks, and that their key is the bracket key from live to final. Verify: `tests/test_feature_docs.py` passes.

## 3. Requirements

- [x] 3.1 Redo the standard review of `week-files` in `openspec/inspection-checklist.md` (Spec Standard Reviews): new 2.2.4 and 2.2.4.1, one SHALL each, parent traces, named tests. Redraw with `python -X utf8 tools/requirements_diagram.py`. Verify: `python -X utf8 -m pytest tests/test_requirements.py -q` passes.

## 4. Verify and Deploy

- [x] 4.1 Run the unit tests (`python -X utf8 -m pytest tests -q --ignore=tests/layout`). Verify: they pass.
- [x] 4.2 Run the bracket layout tests and the Week page's playoff views by name: `tests/layout/test_next_week_final.py` (`test_championship_bracket`, `test_bracket_game_opens_the_game`, `test_second_bracket`, `test_title_line_and_champion`), `tests/layout/test_next_season.py::test_past_bracket`, and the control and accessibility rows for `next-week-playoffs`. Verify: they pass on today's data. The Season page tests that fail because the live data is past the regular season are left to the separate test-data change, and listed in the report.
- [ ] 4.3 After the push and the next cold run, open week 15 on the live site in both leagues: seeds beside every team, both byes in round 1, and a bracket game on the Season page opening that game on the Week page. Verify: screenshots attached to the report.

## Workflow follow-up

- Commit, push and archive with spec sync when the owner asks; fetch first, since the cold refresh commits `data/`.
- Before the push, run the two whole-site accessibility tests by name (`test_accessibility_wcag_22_aa`, `test_touch_targets_on_phones`); the target-size finding on `next-week-playoffs` seen on 2026-12-22 is expected to clear with the bracket's byes back, and is investigated if it does not.
