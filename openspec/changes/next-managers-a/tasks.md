# Tasks

## 1. Data Checks and the Rival Rule

- [x] 1.1 Run `python -X utf8 tools/requirements_impact.py 4.5.7.1`, `4.14.5` and `1.6.14`; note in `notes.md` the listed requirements the change touches. Verify by the note.
- [x] 1.2 Change the nemesis's least games from 4 to 5 in `src/ffapp/managers.py` (4.5.7.1); rename and extend the test to `test_nemesis_needs_five_games_and_breaks_ties_by_deficit`; update `Calculations.txt` section 19. Verify the test passes.
- [x] 1.2a Run `python -X utf8 tools/requirements_impact.py 3.3.9.6.1` and note what it lists. Replace the club score cutoffs with the season-count tiers of design decision 12 in `src/ffapp/roster_war.py` (3.3.9.6.1, 3.3.9.6.1.2 to 3.3.9.6.1.8), set after the awards in `src/ffapp/export.py`. Update `test_club_tiers` and add `test_counted_seasons`, `test_elite_and_solid_seasons`, `test_great_seasons`, `test_legend_rule`, `test_icon_rule`, `test_favorite_rule` and `test_one_step_from_a_tier` to `tests/test_roster_war.py`. Verify they pass.
- [x] 1.2b Rewrite `tools/club_tiers_analysis.py` from the session's exploration script to report the tier counts for each league and Manager and the Legends under the chosen rules (3.3.9.6.2); record its report in `notes.md`. Update `Calculations.txt` section 31, `docs/roster-war.md` with its diagram, and the glossary (Legend, Icon, Favorite, Elite season). Verify the built counts equal design decision 12 (dynasty 14, 30, 34; redraft 9, 12, 38) or record why a later week of data moved them.
- [x] 1.3 Add `test_head_to_head_mirrors` and `test_league_wins_equal_losses` to `tests/test_managers.py` (design decision 9). Run the same checks on the built data of both leagues and record the result, with each dynasty Manager's rival before and after the 5-game rule, in `notes.md`. Verify the tests pass.

## 2. Page Shell and the Wall

- [x] 2.1 Write `tests/layout/managers_states.py` with the states of design decision 10. Verify by importing it in a test run.
- [x] 2.2 Write `site/next/managers.html`, `managers.js` (address state, loading, the two views, the unknown-Manager line) and `managers-text.js` with copy IDs from the next free number (4.16, 4.16.1, 4.16.1.1). New references carry `?v=__BUILD__`. Add `tests/layout/test_next_managers.py` with `test_managers_page`, `test_club_page_address` and `test_unknown_manager`. Verify they pass.
- [x] 2.3 Write `managers-wall.js` and `managers.css`: the cards, the former Managers group and the phone list (4.16.2 to 4.16.2.2; design decision 2). Add `test_wall`, `test_wall_former_managers` and `test_wall_on_a_phone`. Verify they pass.

## 3. Club Page Top Bar

- [x] 3.1 Add the top bar with the colour band, the logo with its fallback, the four figures, the title and toilet bowl medals (drawing A, the bowl, added to `medals.js` as `toilet_bowl`), the picker and the "All Managers" link, and the six tabs with four greyed out (4.16.3 to 4.16.3.3; design decisions 3 and 4). Add `test_club_top_bar`, `test_title_and_toilet_bowl_medals`, `test_manager_picker` and `test_tabs_to_come`. Verify they pass.

## 4. Overview Tab

- [x] 4.1 Write `managers-overview.js`: the four-card Overview and the Roster card with groups, position rank and the WAR bar and the slot colours, with the two new tint tokens added to `tests/test_colour_contrast.py` (4.16.4, 4.16.4.5, 4.16.4.5.1). Add `test_overview_tab`, `test_roster_card` and `test_roster_slot_colours`. Verify it passes.
- [x] 4.2 Add This Season with the Forecast line and the two link cards (4.16.4.1) and Every Season (4.16.4.2). Add `test_this_season_card` and `test_every_season_card`. Verify they pass.
- [x] 4.3 Add Club Legends with the next-tier line (4.16.4.3). Add `test_club_legends_card`. Verify it passes.
- [x] 4.4 Add the former Manager's Overview (4.16.4.4; design decision 7). Add `test_former_manager_page`. Verify it passes.

## 5. Head to Head Tab

- [x] 5.1 Write `managers-h2h.js`: the rows with the difference bar, the small-sample mark, and the phone rows that open (4.16.5, 4.16.5.1). Add `test_head_to_head` and `test_h2h_small_sample`. Verify they pass.
- [x] 5.2 Add the rival card with the next meeting, and the favourite, toughest and most-played cards (4.16.5.2, 4.16.5.3). Add `test_rival_card` and `test_h2h_titles`. Verify they pass.

## 6. Manager Name Links

- [x] 6.1 Write a script that lists every place a Manager's name is written on `/next/` (file, line, whether the id is at hand, whether it sits in a card that is a link or in a button). Save the list in `notes.md`.
- [x] 6.2 Give `site/next/names.js` the Manager link form (design decision 8) and pass the Manager's id at every listed place on Season, Players and History. Add `tests/layout/test_next_manager_links.py` with `test_manager_names_link` (9.9.11). Verify it passes, and that those pages' own layout test files pass unchanged.
- [x] 6.3 Pass the id on Home and Week, with the name inside a link card opening the club page (9.9.11.1). Add `test_manager_names_in_linked_cards`. Verify it passes, and that `test_next_home.py`, `test_next_week.py` and `test_next_week_final.py` pass unchanged.
- [x] 6.4 Forward `history.html?manager=<id>` to the club page, remove the History card and its styles, and drop `formerHref` and `managerHref` (4.14.5, 1.6.14; design decision 7). Rename the History test to `test_former_manager_address`; update `test_former_managers` in `test_next_season.py`. Verify both pass.

## 7. Phone Layout and Text Fit

- [x] 7.1 Lay the club page out below 700 px (4.16.6). Add `test_club_page_on_a_phone`. Verify it passes.
- [x] 7.2 Add `test_managers_text_fit` over the states of design decision 10 (4.16.7), using `tests/layout/textfit.py`. Fix every finding in the stylesheet, not by exemption. Verify it passes in Chromium, WebKit and Firefox.

## 8. Controls, Copy and Checks

- [x] 8.1 Add the views (`next-managers`, `next-manager`, `next-manager-h2h`, `next-manager-former`, `next-manager-unknown`) and every control (wall cards, the picker, the tabs, the link cards, the Head to Head rows that open, Manager name links) to `tests/layout/controls.py`. Run the layout and control checks for the new views and verify they pass.
- [x] 8.2 Run `python -X utf8 -m ffapp site-copy`, then `python -X utf8 -m pytest tests/test_site_copy.py tests/test_nomenclature.py tests/test_colour_contrast.py tests/test_next_site.py`. Ask the owner before any `--apply`. Verify the tests pass.
- [x] 8.3 Run the two whole-site checks by name and verify both pass: `python -X utf8 -m pytest "tests/layout/test_accessibility.py::test_touch_targets_on_phones" "tests/layout/test_accessibility.py::test_accessibility_wcag_22_aa"`.
- [x] 8.4 Take pictures of the wall and both tabs at 390 and 1280 px for a current Manager in each league, a former Manager and the longest state, and set them beside boards R7-Overview, R7-H2H and R14-Managers for the owner. Record each departure from the boards in `notes.md`. Verify by the pictures in the scratchpad.

## 9. Docs, Requirements and Run Time

- [x] 9.1 Write `docs/manager-club-page.md` and `tools/manager_club_page_diagram.py` and register them with the new site files in `tests/test_feature_docs.py`; update `docs/next-site.md` and the glossary (Club page, Wall). Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.
- [x] 9.2 Add the dated standard review of `manager-club-page` and redo those of `next-site`, `history-page`, `season-page` and `manager-history` in `openspec/inspection-checklist.md`; redraw with `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.
- [x] 9.3 Run the full unit suite, `python -X utf8 -m pytest tests --ignore=tests/layout`, and the whole layout check in Chromium, WebKit and Firefox with every duration printed. Verify all pass by exit code.
- [x] 9.4 Rewrite `tests/layout/weights.json` with `tools/layout_weights.py` from that run. Verify `python -X utf8 -m pytest tests/test_layout_shards.py` passes and record the longest dealt shard in `notes.md`.
- [x] 9.5 Update the redesign roadmap page (next-managers-a built) and republish it. Verify by the page's link.

## 10. Owner Review of the Built Page (2026-12-08)

- [x] 10.1 Balance the Overview: two columns from 1160 px, Club Legends beside a long roster and across the page below a short one (4.16.4.6). Add `test_overview_columns_are_even`. Verify it passes for all 24 current Managers.
- [x] 10.2 Add the keeper-eligible badge to the redraft roster (4.16.4.5.2). Add `test_keeper_eligible_badge`. Verify it passes.
- [x] 10.3 Remove the "one elite season from" lines from Club Legends (4.16.4.3). Verify `test_club_legends_card` passes.
- [x] 10.4 Redraw Every Season as a line of final places with the Champion and Toilet Bowl medals (4.16.4.2). Verify `test_every_season_card` passes.
- [x] 10.5 Run the text fit test in three browsers, the two whole-site accessibility tests by name and every layout test on the Managers views. Verify all pass by exit code.

## Workflow Follow-Up

- After the owner asks for the commit: commit, rerun `python -X utf8 -m pytest tests/test_requirements.py` and re-date every review and inspection it reports, repeating until it passes; only then fetch, rebase and push.
- After the push, read the Site deploy run: every job passed and every layout shard finished inside 20 minutes; record the times in `notes.md`.
- Archive with spec sync when the owner asks.
