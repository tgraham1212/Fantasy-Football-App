# Tasks

## 1. Analysis First

- [x] 1.1 Run `python -X utf8 tools/requirements_impact.py` for 4.16.1, 4.16.3.2 and 4.16.6 and record in `notes.md` what each touches (at proposal time: 4.16.1 has one child, 4.16.1.1; 4.16.3.2 has none; 4.16.6 gains the child 4.16.8.3.4). Verify the notes list every requirement the tool names below each.
- [x] 1.2 Write `tools/report_card_analysis.py`: for both leagues, a table of the nine measures for every current Manager with rank, ties and Managers without a value, and the lineup comparison by position, with `--csv` for a spreadsheet. Verify it runs on the built data and record the tables in `notes.md` for the owner.
- [x] 1.3 Check the luck figures the Records tab shows against each other on the built data: in each league the all-play wins equal the all-play losses and wins above pace sum to 0, plus or minus 0.05. Record the sums in `notes.md`.

## 2. Season Roster Rank (roster-war 3.3.9.3.1)

- [x] 2.1 Add `test_season_roster_rank` to `tests/test_roster_war.py` (twelve rosters ranked 1 to 12; a Manager with no roster that season has no rank). Verify it fails.
- [x] 2.2 Write the rank into each season's totals in `src/ffapp/roster_war.py`. Verify the test passes and `python -X utf8 -m pytest tests/test_roster_war.py` passes.
- [x] 2.3 Update `Calculations.txt` section 31 and `docs/roster-war.md`, and redraw with `python -X utf8 tools/roster_war_diagram.py` (and the three diagrams that share its drawing code if their output changes). Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.

## 3. Lineup Comparison (manager-history 4.5.14 to 4.5.14.2)

- [x] 3.1 Add `test_lineup_comparison`, `test_lineup_eligibility` and `test_lineup_average_and_rank` to `tests/test_managers.py` on hand-built rosters: two running back slots and a flex; a star on injured reserve; a taxi Player; a Player with 2 games; a position nobody can fill; twelve Managers ranked. Verify they fail.
- [x] 3.2 Write the lineup comparison in `src/ffapp/managers.py` and add `lineup` to each current Manager in `managers_export`. Verify the three tests pass.
- [x] 3.3 Rebuild (`python -X utf8 -m ffapp build`, then `git checkout -- data/odds data/games`) and verify with the analysis tool that every current Manager in both leagues has a value and a rank at every position, or record the exceptions in `notes.md`.

## 4. Report Card (manager-history 4.5.15 to 4.5.15.2)

- [x] 4.1 Add `test_report_card_measures`, `test_report_card_ranks_and_ties` and `test_report_card_without_a_value` to `tests/test_managers.py`: the nine values from a hand-built Manager file and trade rankings; FAAB overpaid ranked lowest first; three Managers tied on a rank; three of twelve without a trade ranked out of 9. Verify they fail.
- [x] 4.2 Write the report card function in `src/ffapp/managers.py` and call it from `src/ffapp/export.py` after the trades file is built, writing `managers.json` after it. Verify the three tests pass and `tests/test_export.py` passes.
- [x] 4.3 Rebuild and verify the built file equals the analysis tool on every Manager and measure in both leagues. Record the counts of ties and of Managers without a value in `notes.md`.
- [x] 4.4 Update `Calculations.txt` section 19 with the lineup comparison and the report card, and add the new terms to `openspec/glossary.md` (Best Lineup on Paper, Report card, All-play win rate where missing). Verify `python -X utf8 -m pytest tests/test_requirements.py -k glossary` passes.

## 5. Tabs and Address (manager-club-page 4.16.1, 4.16.3.2)

- [x] 5.1 Update `test_club_page_address` and `test_tabs_to_come` in `tests/layout/test_next_managers.py` for the four open tabs and the two to come. Verify they fail.
- [x] 5.2 Open the two tabs in `site/next/managers.js` and `managers.html` (containers, the tab list, loading `records.json` for the Records tab), with empty modules `managers-players.js` and `managers-records.js` carrying `?v=__BUILD__` on every import. Verify the two tests pass and the picker keeps the open tab.

## 6. Players Tab (manager-club-page 4.16.8 to 4.16.8.4)

- [x] 6.1 Create `tests/layout/test_next_manager_tabs.py` with `test_players_tab`, `test_best_lineup_card` and `test_war_by_position_card`. Verify they fail.
- [x] 6.2 Write Best Lineup on Paper (table and radar) and WAR by Position in `managers-players.js`, with text in `managers-text.js` under new copy IDs. Verify the three tests pass.
- [x] 6.3 Add `test_roster_war_grid`, `test_grid_order`, `test_grid_filters` and `test_grid_scrolls_in_its_box`. Verify they fail.
- [x] 6.4 Write the WAR grid: rows, season cells, the running total line, Weeks and Total, the sticky heading in the 12-row box, the position picker, the name search and the sorting headings. Verify the four tests pass, in both leagues (dynasty five seasons, redraft six).
- [x] 6.5 Add `test_grid_on_a_phone` and write the phone list (15 rows, "Show all", rows that open). Verify it passes at 360 and 390 px.
- [x] 6.6 Add `test_former_manager_tabs` (the Players half) and draw a former Manager's Players tab without the lineup card. Verify it passes.

## 7. Records Tab (manager-club-page 4.16.9 to 4.16.9.5)

- [x] 7.1 Add `test_records_tab`, `test_report_card`, `test_report_card_without_a_value` and `test_best_and_weakest`. Verify they fail.
- [x] 7.2 Write Best At and Weakest At and the nine report card cards with rank chips and dot strips in `managers-records.js`. Add any new colour pair to `tests/test_colour_contrast.py`. Verify the four tests and `python -X utf8 -m pytest tests/test_colour_contrast.py` pass.
- [x] 7.3 Add `test_personal_records`, `test_league_records_held` and `test_luck_card`, then write the three parts. Verify the tests pass.
- [x] 7.4 Extend `test_former_manager_tabs` for the Records half and draw a former Manager's Records tab without the report card. Verify it passes.

## 8. Phone, Fit and Accessibility (4.16.6, 4.16.7)

- [x] 8.1 Extend `test_club_page_on_a_phone` for the two tabs (one column, 48 px rows and controls, no sideways scroll) and fix what it finds. Verify it passes.
- [x] 8.2 Extend `tests/layout/managers_states.py` so the "longest" state fills the new fields (longest names in the lineup and the grid, widest numbers on every card, every record held, three measures tied) and the "first" state has no finished season. Add the two tabs to `test_managers_text_fit`. Fix every finding in the stylesheet, not by exemption. Verify it passes in Chromium, WebKit and Firefox.
- [x] 8.3 Register the new controls (the grid's position picker, search, sorting headings, the scroll box, the phone rows and "Show all", the two tab links) and the views `next-manager-players`, `next-manager-records` and their former Manager forms in `tests/layout/controls.py`. Verify `python -X utf8 -m pytest tests/layout -k "controls or coverage"` passes.
- [x] 8.4 Run `python -m ffapp site-copy`. Verify `python -X utf8 -m pytest tests/test_site_copy.py` passes; if it reports pending copy edits, ask the owner before applying.
- [x] 8.5 Run the two whole-site checks by name and verify both pass: `python -X utf8 -m pytest "tests/layout/test_accessibility.py::test_touch_targets_on_phones" "tests/layout/test_accessibility.py::test_accessibility_wcag_22_aa"`.
- [x] 8.6 Take pictures of both tabs at 390 and 1280 px for a dynasty Manager, a redraft Manager without a trade and a former Manager, compare them with the boards, and record the departures in `notes.md` for the owner.

## 9. Documents, Reviews and the Whole Check

- [x] 9.1 Update `docs/manager-club-page.md` (Code, Runs, Tests; sources; calculations; where it shows) and `tools/manager_club_page_diagram.py`, register the new files in `tests/test_feature_docs.py`, and redraw. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.
- [x] 9.2 Redo the dated standard reviews of `manager-club-page`, `manager-history` and `roster-war` in `openspec/inspection-checklist.md` and redraw with `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.
- [x] 9.3 Run the full unit suite, `python -X utf8 -m pytest tests --ignore=tests/layout`, and the whole layout check in Chromium, WebKit and Firefox with every duration printed. Verify all pass by exit code, on data rebuilt from the latest fetched records.
- [x] 9.4 Rewrite `tests/layout/weights.json` with `tools/layout_weights.py` from that run (shard 7 ran 18.8 of 20 minutes after next-managers-a). Verify `python -X utf8 -m pytest tests/test_layout_shards.py` passes and record the dealt minutes of each shard in `notes.md`.
- [x] 9.5 Update the redesign roadmap page (next-managers-b built) and republish it. Verify by the page's link.

## Workflow Follow-Up

- After the owner asks for the commit: commit, rerun `python -X utf8 -m pytest tests/test_requirements.py` and re-date every review and inspection it reports, repeating until it passes; only then fetch, rebase and push, never chained after a piped test run.
- After the push, read the Site deploy run: every job passed and every layout shard finished inside 20 minutes; record the times in `notes.md`.
- Archive with spec sync when the owner asks.
