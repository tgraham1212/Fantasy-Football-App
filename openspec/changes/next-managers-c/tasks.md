# Tasks

## 1. Analysis First

- [x] 1.1 Run `python -X utf8 tools/requirements_impact.py` for 4.16.1, 4.16.3.2 and 4.16.6 and record in `notes.md` what each touches (at proposal time: 4.16.1 has the child 4.16.1.1; 4.16.3.2 has none; 4.16.6 has the child 4.16.8.3.4 and gains 4.16.5.4.1, 4.16.10.6 and 4.16.11.5). Verify the notes list every requirement the tool names below each.
- [x] 1.2 Write `tools/manager_tabs_analysis.py`: for both leagues, a table for every Manager of trades, record, net Initial and Full Chain WAR with ranks, partners, picks, hits, busts, steals, reaches, total WAR against slot with rank, and the ten Players who scored most against them, each worked out again from `trades.json`, `draft.json` and the Player files, with `--csv` for a spreadsheet. Verify it runs on the built data and record the tables in `notes.md` for the owner.
- [x] 1.3 Check the figures against each other on the built data and record the sums in `notes.md`: in each league the partners' trade counts sum to twice the two-sided trades plus the extra sides of larger ones; each Manager's partner margins sum to their net margin, plus or minus 0.05; each Manager's picks over the drafts equal their all-drafts count.

## 2. Trade Ranks and Partners (league-trades 4.13.7.1, 4.13.10)

- [x] 2.1 Add `test_manager_trade_ranks` and `test_trade_partners` to `tests/test_trades.py` (fifteen Managers ranked; two level on trade count; a league without Full Chain; three trades with one partner, one even; a three-sided trade). Verify they fail.
- [x] 2.2 Write the ranks and the partners list in `src/ffapp/trades.py`, using `manager_report.rank_among` for ties. Verify the two tests and `python -X utf8 -m pytest tests/test_trades.py` pass.
- [x] 2.3 Update `Calculations.txt` section 28 and `docs/trades.md`, and redraw its diagram if the drawing changes. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.

## 3. Rank Over All Drafts (league-draft 4.11.4.2)

- [x] 3.1 Add `test_all_drafts_rank` to `tests/test_draft.py` (sixteen Managers; two level at the top). Verify it fails.
- [x] 3.2 Write `rank` and `of` into each all-drafts row in `src/ffapp/draft.py`. Verify the test and `python -X utf8 -m pytest tests/test_draft.py` pass.
- [x] 3.3 Update `Calculations.txt` section 25 and `docs/draft.md`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.

## 4. Players Against a Manager (manager-history 4.5.16, 4.5.16.1)

- [x] 4.1 Add `test_scored_most_against` and `test_scored_most_against_order` to `tests/test_managers.py` on hand-built starts: eight starts for 128.7 points with a 3-5 record; six Players only; two Players level on points with 5 and 6 starts; a game outside the Meaningful Games left out. Verify they fail.
- [x] 4.2 Build the list from `player_journey.league_against` and add `against` to every Manager in the Manager file; move the writing of `managers.json` in `src/ffapp/export.py` if the Player records are built after it. Verify the two tests and `tests/test_export.py` pass.
- [x] 4.3 Rebuild (`python -X utf8 -m ffapp build`, then `git checkout -- data/odds data/games`) and verify with the analysis tool that every Manager's list equals the Player files' rows, in both leagues. Record the result in `notes.md`.
- [x] 4.4 Update `Calculations.txt` section 19 (with a pointer from section 35) and add any new term to `openspec/glossary.md`. Verify `python -X utf8 -m pytest tests/test_requirements.py -k glossary` passes.

## 5. Tabs and Address (manager-club-page 4.16.1, 4.16.3.2)

- [x] 5.1 Update `test_club_page_address` and rename `test_tabs_to_come` to `test_six_open_tabs` in `tests/layout/test_next_managers.py` for six open tabs. Verify they fail.
- [x] 5.2 Open the two tabs in `site/next/managers.js` and `managers.html` (containers, the tab list, loading `trades.json` and `draft.json` on first opening), with empty modules `managers-trades.js` and `managers-drafts.js` carrying `?v=__BUILD__` on every import. Verify the two tests pass and the Manager picker keeps the open tab.

## 6. Trades Tab (manager-club-page 4.16.10 to 4.16.10.6)

- [x] 6.1 Create `tests/layout/test_next_manager_trades.py` with `test_trades_tab`, `test_trade_tiles` and `test_trade_partners_card`. Verify they fail.
- [x] 6.2 Write the tiles and Trade Partners in `managers-trades.js`, with text in `managers-text.js` under new copy IDs. Verify the three tests pass in both leagues.
- [x] 6.3 Add `test_best_and_worst_trades`, `test_every_trade`, `test_trade_pickers` and `test_margin_on_the_result`. Verify they fail.
- [x] 6.4 Write Best Trades, Worst Trades and Every Trade with its pickers, the result mark's hover and spoken text, and each row's link to History's trade page, sharing History's row helpers where they fit. Verify the four tests pass.
- [x] 6.5 Add `test_manager_with_no_trades` and `test_trades_on_a_phone`, then write the no-trades form and the phone list (10 rows, "Show all"). Verify they pass at 360 and 390 px.

## 7. Drafts Tab (manager-club-page 4.16.11 to 4.16.11.5)

- [x] 7.1 Add `test_drafts_tab`, `test_draft_tiles`, `test_class_by_class` and `test_class_still_moving`. Verify they fail.
- [x] 7.2 Write the tiles and Class by Class in `managers-drafts.js`. Add any new colour pair to `tests/test_colour_contrast.py`. Verify the four tests and `python -X utf8 -m pytest tests/test_colour_contrast.py` pass.
- [x] 7.3 Add `test_best_and_worst_picks`, `test_every_pick`, `test_pick_filters` and `test_picks_scroll_in_their_box`. Verify they fail.
- [x] 7.4 Write Best Picks, Worst Picks and Every Pick, reusing the roster WAR grid's box, pickers and sorting headings. Verify the four tests pass in both leagues (a dynasty Manager with 24 picks, a redraft Manager with 84).
- [x] 7.5 Add `test_drafts_on_a_phone` and write the phone form (tiles two across, the class strip, two-line rows, 15 then "Show all"). Verify it passes at 360 and 390 px.

## 8. Scored Most Against and Former Managers (4.16.5.4, 4.16.5.4.1, 4.16.12)

- [x] 8.1 Add `test_scored_most_against_card` and `test_scored_most_against_on_a_phone`. Verify they fail.
- [x] 8.2 Write the card in `managers-h2h.js` under the opponents table, with a help tip for Against Usual. Verify the two tests and the existing Head to Head tests pass.
- [x] 8.3 Add `test_former_manager_trades_and_drafts` and verify a former Manager with trades, and one without, draw as the requirement says; fix what it finds.

## 9. Phone, Fit and Accessibility (4.16.6, 4.16.7)

- [x] 9.1 Extend `test_club_page_on_a_phone` for the two tabs and the new card (one column, 48 px rows and controls, no sideways scroll of the page) and fix what it finds. Verify it passes.
- [x] 9.2 Extend `tests/layout/managers_states.py` so the "longest" state fills the new fields (longest Player and Manager names in every trade, pick and against row, a trade of the most assets stored, widest numbers on every tile) and the "first" state has no trade and no graded pick. Add the two tabs to `test_managers_text_fit`. Fix every finding in the stylesheet, not by exemption. Verify it passes in Chromium, WebKit and Firefox.
- [x] 9.3 Register the new controls (the Season and With pickers, the pick pickers and sorting headings, the picks box, the class strip, both "Show all" buttons, the trade row links, the two tab links) and the views `next-manager-trades`, `next-manager-drafts` and their former Manager and no-trades forms in `tests/layout/controls.py`. Verify `python -X utf8 -m pytest tests/layout -k "controls or coverage"` passes.
- [x] 9.4 Run `python -m ffapp site-copy`. Verify `python -X utf8 -m pytest tests/test_site_copy.py` passes; if it reports pending copy edits, ask the owner before applying.
- [x] 9.5 Run the two whole-site checks by name and verify both pass: `python -X utf8 -m pytest "tests/layout/test_accessibility.py::test_touch_targets_on_phones" "tests/layout/test_accessibility.py::test_accessibility_wcag_22_aa"`.
- [x] 9.6 Take pictures of both tabs and the Head to Head card at 390 and 1280 px for a dynasty Manager, a redraft Manager, a Manager with no trades and a former Manager, compare them with board R16-ManagerTabs section by section, and record every departure in `notes.md` for the owner.

## 10. Documents, Reviews and the Whole Check

- [x] 10.1 Update `docs/manager-club-page.md` (Code, Runs, Tests; sources; calculations; where it shows) and `tools/manager_club_page_diagram.py`, register the new files in `tests/test_feature_docs.py`, and redraw. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.
- [x] 10.2 Redo the dated standard reviews of `manager-club-page`, `manager-history`, `league-trades` and `league-draft` in `openspec/inspection-checklist.md` and redraw with `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.
- [x] 10.3 Run the full unit suite, `python -X utf8 -m pytest tests --ignore=tests/layout`, and the whole layout check in Chromium, WebKit and Firefox with every duration printed. Verify all pass by exit code, on data rebuilt from the latest fetched records.
- [x] 10.4 Rewrite `tests/layout/weights.json` with `tools/layout_weights.py` from that run. Verify `python -X utf8 -m pytest tests/test_layout_shards.py` passes and record the dealt minutes of each shard in `notes.md`.
- [x] 10.5 Update the redesign roadmap page (next-managers-c built) and republish it. Verify by the page's link.

## Workflow Follow-Up

- After the owner asks for the commit: commit, rerun `python -X utf8 -m pytest tests/test_requirements.py` and re-date every review and inspection it reports, repeating until it passes; only then fetch, rebase and push, never chained after a piped test run.
- After the push, read the Site deploy run: every job passed and every layout shard finished inside 20 minutes; record the times in `notes.md`. A job that stops in "Install WebKit and Firefox" is rerun, not a test failure.
- Archive with spec sync when the owner asks.
