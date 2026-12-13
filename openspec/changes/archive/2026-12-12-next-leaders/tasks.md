# Tasks

## 1. Leaders File

- [x] 1.1 Write `src/ffapp/leaders.py`: startable positions from `roster_positions`, every stat line scored with the league's scoring, week and season lists of 5 with ties by name, and where each leader was. Verify with `tests/test_leaders.py` (`test_leaders_file`, `test_startable_positions`, `test_free_agents_count`, `test_where_a_leader_was`, `test_ties_by_name`).
- [x] 1.2 Call it from `export_site()`, write `site/data/<league>/leaders.json` and list it in `index.json`; verify `python -m ffapp build` writes both leagues' files and `git checkout -- data/games` leaves the tree clean.
- [x] 1.3 Check the week 13 lists against a hand count from the stats file for one position per league; verify the top 5 agree with Sleeper's points for the rostered leaders within 0.05.
- [x] 1.4 Add section 36, Leaders, to `Calculations.txt`; verify `tests/test_calculations_doc.py` passes.

## 2. Live Bundle

- [x] 2.1 Add the leaders file to `bundle_files()` in `src/ffapp/hot.py`; verify with the new `test_bundle_carries_the_leaders` in `tests/test_hot.py`.
- [x] 2.2 Update `docs/refresh-modes.md` (bundle contents) and redraw its diagram; verify `tests/test_feature_docs.py` passes.

## 3. Leaders Strip

- [x] 3.1 Write `site/next/leaders.js` and `site/next/leaders.css` (with `?v=__BUILD__`), load them from the shell on every `/next/` page, and draw the strip at 1000 px and wider in its own box after the header. Verify with `test_strip_on_every_page` in the new `tests/layout/test_next_leaders.py`.
- [x] 3.2 Animate the week pass, the turn to season and back at 80 px a second; season only before kickoff and in the off-season. Verify with `test_week_then_season` and `test_season_only_before_kickoff`.
- [x] 3.3 Stop under pointer and focus, a 48 px pause button kept for the tab, the label button that switches lists, and no motion under reduced motion. Verify with `test_strip_stops_and_pauses`, `test_label_switches_the_list` and `test_still_under_reduced_motion`.
- [x] 3.4 Manager dots, the free agent's hollow gold dot and the tooltips; redraw on a live update without restarting the pass. Verify with `test_where_a_leader_is` and `test_strip_follows_live_updates`.
- [x] 3.5 Register the label and pause buttons in `tests/layout/controls.py`, give every string a copy ID and run `python -m ffapp site-copy`; verify the registry and site-copy tests pass.
- [x] 3.6 Check any new colour pairing in `tests/test_colour_contrast.py`; verify it passes.

## 4. Recap Top Players

- [x] 4.1 Draw the top 3 per position for the recap's week beside the season table at 1000 px and wider and under it below; verify with `test_top_players` in `tests/layout/test_next_week_final.py` at 1280 and 390 px.
- [x] 4.2 Keep the Manager column and the Record and Points columns in view while the week columns scroll; update `test_season_table` and verify it passes.

## 5. Requirements, Docs and Whole-Site Checks

- [x] 5.1 Write `docs/leaders.md` and `tools/leaders_diagram.py`, register them in `tests/test_feature_docs.py`; update `docs/next-site.md` and `docs/recap.md` and redraw their diagrams; verify `tests/test_feature_docs.py` passes.
- [x] 5.2 Add the dated reviews of `league-leaders`, `live-refresh`, `next-site` and `week-page` to `openspec/inspection-checklist.md` and redraw the requirements diagrams; verify `tests/test_requirements.py` passes.
- [x] 5.3 Run `openspec validate next-leaders --strict`; verify the change is valid.
- [x] 5.4 Run the whole unit suite and the whole layout check with `python -X utf8 tools/layout_run.py`, including the two whole-site accessibility tests; verify all pass and report the layout run's minutes.
- [x] 5.5 Look at Home, Week, Season and a week 13 recap at 1280 and 1000 px beside the Design Pass Mockup, and at 768 px for no strip; verify each matches.

## Workflow follow-up

- Commit, push and watch the deploy when the owner asks.
- Look at the strip during a live slate before archiving.
- Update and republish the roadmap artifact after each step.
- Archive the change with spec sync when the owner asks.
