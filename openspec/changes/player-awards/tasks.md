# Tasks

## 1. Player Bios

- [x] 1.1 Add the bios record to `store.py` (`data/players/bios.json`: read, write, path) and verify a round-trip test in `tests/test_bios.py` passes
- [x] 1.2 Write `src/ffapp/bios.py`: slim Sleeper's Player list to fantasy positions and the listed fields, keep bios of Players who left the list, set the rookie season once (6.8, 6.8.1, 6.8.2); verify `tests/test_bios.py::test_bios_keep_fantasy_positions_and_the_listed_fields`, `::test_rookie_season_is_set_once` and `::test_a_player_who_leaves_the_list_keeps_his_bio` pass
- [x] 1.3 Add the weekly gate and the failure path, and call the save from the refresh with the Player list it already downloads (6.8.3, 6.8.4); verify `::test_bios_are_saved_at_most_weekly` and `::test_failed_fetch_leaves_bios_unchanged` pass and that no new request to Sleeper is made (by inspection: `cmd_snapshot` in `cli.py` calls `players()` once and passes that payload to the bios save)
- [x] 1.4 Add the draft fallback for Players with no bio (6.8.1.1); verify `::test_rookie_season_falls_back_to_the_draft` passes
- [x] 1.5 Run the first save by hand, leaving `data/players/bios.json` for the change's commit; verify the file holds a birth date for 95% or more of the Players with a 2026 WAR row, and report the count without one

## 2. Analysis Before the Rules Are Pinned

- [x] 2.1 Check, per league and season, whether stored matchups separate bench, IR and taxi; write the finding into `design.md` (Risks) and verify by listing the seasons with and without groups
- [x] 2.2 Write `tools/awards_analysis.py`: for every league and season print each award's top five to a CSV (MVP by score and by WAR, Most Improved by WAR gain and by score gain, 12th Man, playoff MVPs at margins of 10, 15 and 20 points, Manager of the Year parts at both wins-per-point rates); verify the 2026 dynasty MVP scores match the explore (4.39, 3.66, 3.13 through Week 12) within 0.01
- [x] 2.3 Give the owner the CSV and get the three TBR values settled (Most Improved measure, losing-side margin, wins-per-point rate); update the three requirements and remove their TBR lines; verify `openspec validate player-awards --strict` passes

## 3. Player Awards

- [x] 3.1 Write `src/ffapp/awards.py` with the starter pool, the MVP score and the Most Valuable Player (3.7.1, 3.7.1.1, 3.7.1.2); verify `tests/test_awards.py::test_mvp_score_is_war_in_pool_standard_deviations`, `::test_pool_leaves_the_player_out` and `::test_mvp_is_the_highest_score_with_war_breaking_ties` pass
- [x] 3.2 Add the All-Fantasy teams from the league's roster positions (3.7.2); verify `::test_all_fantasy_teams_follow_the_lineup_slots` passes for a league with a kicker and one without
- [x] 3.3 Add Rookie of the Year and the All-Rookie Team (3.7.3, 3.7.3.1); verify `::test_rookie_of_the_year_is_the_best_first_season_war` and `::test_all_rookie_team_ranks_by_points` pass
- [x] 3.4 Add Comeback Player and Most Improved (3.7.4, 3.7.5); verify `::test_comeback_needs_a_short_season_and_an_earlier_good_one` and `::test_most_improved_rules` pass
- [x] 3.5 Add the 12th Man with bench weeks (3.7.6, 3.7.6.1); verify `::test_twelfth_man_counts_good_bench_weeks_only` and `::test_ir_and_taxi_weeks_are_not_bench_weeks` pass
- [x] 3.6 Add the Championship and Semi-Finals MVPs from the winners bracket, with the losing-side margin and the pending state (3.7.7, 3.7.7.1, 3.7.9.1); verify `::test_playoff_mvps_come_from_the_winning_side`, `::test_losing_side_mvp_needs_the_margin` and `::test_playoff_awards_are_pending_until_final` pass
- [x] 3.7 Add the award credit rules (3.7.8, 3.7.8.1); verify `::test_award_is_credited_to_the_season_end_manager` and `::test_playoff_mvp_is_credited_to_the_starting_manager` pass
- [x] 3.8 Add the Calculations.txt section for the Player awards and verify `tests/test_calculations_doc.py` passes

## 4. Manager of the Year

- [x] 4.1 Add the four parts and the total (4.15, 4.15.1 to 4.15.4), reading lineup choices, the trades export, the draft export and roster WAR for same-season pickups; verify `::test_manager_of_the_year_is_the_sum_of_four_parts`, `::test_lineup_part_converts_points_to_wins`, `::test_trades_part_is_war_received_minus_given`, `::test_draft_part_is_war_over_expected` and `::test_pickups_part_is_same_season_war` pass
- [x] 4.2 Add wins and losses to each entry (4.15.5); verify `::test_manager_entry_carries_the_record` passes
- [x] 4.3 Add the Manager of the Year paragraphs to the Calculations.txt awards section, with the wins-per-point rate; verify `tests/test_calculations_doc.py` passes

## 5. Races and Export

- [x] 5.1 Add the races for the season in progress: five leaders, scores and the gap (3.7.9); verify `::test_races_list_five_leaders_and_the_gap` passes
- [x] 5.2 Add `awards_export` to `export.py` after the draft export, write `site/data/<league>/awards.json`, name it in the league index, and add the per-Player honours index (3.7, 3.7.10); verify `::test_every_finished_season_has_every_award` and `::test_awards_file_shape` pass and `python -X utf8 -m ffapp build` writes both files
- [x] 5.3 Verify the file is repeatable (3.7.10.1): `::test_awards_file_is_repeatable` passes
- [x] 5.4 Compare the built 2026 dynasty file with the explore boards (MVP order, All-Fantasy first team, 12th Man order) and report any difference with its cause

## 6. Documentation and Standards

- [x] 6.1 Write `docs/player-awards.md` (Code, Runs, Tests; Diagram; sources, storage, calculations, where it shows; Keeping This Document Current) and `tools/player_awards_diagram.py`; register both in `tests/test_feature_docs.py` with `src/ffapp/awards.py`, `src/ffapp/bios.py`, `tools/awards_analysis.py`, `tests/test_awards.py` and `tests/test_bios.py`; verify `tests/test_feature_docs.py` passes
- [x] 6.2 Add the new terms specs use (MVP score, starter pool, bench week, wins per point) to `openspec/glossary.md` where a new reader could not guess them; verify `tests/test_requirements.py::test_glossary_entries_are_used` passes
- [x] 6.3 Add the dated standard reviews for the `player-awards` and `player-bios` specs to `openspec/inspection-checklist.md`, update `docs/requirements.md`, and redraw the diagrams with `python -X utf8 tools/requirements_diagram.py`; verify `tests/test_requirements.py` passes with no baseline growth

## 7. Integration Check

- [x] 7.1 Run the whole unit suite (`python -X utf8 -m pytest tests --ignore=tests/layout`) and `openspec validate player-awards --strict`; verify both pass
- [x] 7.2 Run `python -X utf8 -m ffapp build`, then `git status` to confirm only `data/players/bios.json` is new under `data/`, and restore any other `data/` change the build made

## Workflow follow-up

- Commit and push when the owner asks (fetch first: the refresh commits `data/` every 15 minutes in season).
- Update and republish the roadmap page after the change ships.
- Archive with spec sync when the owner asks.
