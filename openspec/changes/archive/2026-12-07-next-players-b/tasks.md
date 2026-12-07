# Tasks

## 1. Profile Data (Build)

- [x] 1.1 Write `src/ffapp/player_profile.py`: the Player's identity, bio and season totals from the WAR records, the bios and `roster-war.json`, and the name list (3.9.11). Add `tests/test_player_profile.py` with `test_profile_files`. Verify it passes.
- [x] 1.2 Add floor, ceiling and consistency, and the rating percentiles against the position's pool of 6 or more weeks played, with pool size (3.9.11.1, 3.9.11.2; design decision 3). Add `test_rating_percentiles` and `test_floor_ceiling_consistency`. Verify they pass.
- [x] 1.3 Add the NFL numbers for each position with their percentiles, the reversed measures and the small-base floors (3.9.11.3; design decision 4). Before coding, confirm by script that every stat key in the lists is present in the 2021 and 2026 stat files; record any swap in `notes.md`. Add `test_stat_percentiles`. Verify it passes.
- [x] 1.4 Add the health record from the injury reports, the current-status files and the stat lines (3.9.11.4; design decision 5). Add `test_health_record`. Verify it passes.
- [x] 1.5 Add the season rows by Manager with the Free agent row, and the game lines: opponent, points, stat columns, slot from the week files (2026 on) or started and bench from the stored matchups, WPA where stored, and the league's playoff mark (3.9.11.5; design decision 6). Add `test_game_lines`. Verify it passes.
- [x] 1.6 Add honours from `awards.json` and the titles (3.9.11.7), the acquired line (draft pick, trade or pickup) and the draft grade. Add `test_honours`. Verify it passes.
- [x] 1.7 Add the sentence facts in the rule order of design decision 7 (3.9.11.6). Add `test_sentence_facts` with one case for each of the eleven rules. Verify it passes.
- [x] 1.8 Write the files from `src/ffapp/export.py` (`players/p/<id>.json`, `players/names.json`, the `profiles` index entry). Update `tests/test_export.py`. Run `python -X utf8 -m ffapp build`, then restore `data/odds` and `data/games` with `git checkout`.
- [x] 1.9 Check the built files by script and record the results in `notes.md`: (a) the file count equals the Players with a WAR record in each league; (b) total and largest file size, against the 25 MB line of design decision 2; (c) for every Player and season, WAR, points per game, MVP score and WPA equal the hub file, and the Seasons rows (Managers and Free agent) add up to his season games and WAR; (d) Jahmyr Gibbs's numbers equal board R11-PlayerProfile to the shown decimals. Save a CSV of every Player's 2026 ratings and tiers in the scratchpad for the owner.
- [x] 1.10 Add section 34, Player Profile Measures, to `Calculations.txt` and register `player_profile.py` in `tests/test_calculations_doc.py`. Add Floor, Ceiling, Consistency and Tier to `openspec/glossary.md`. Verify `python -X utf8 -m pytest tests/test_calculations_doc.py` passes.

## 2. Page Shell and Top Bar

- [x] 2.1 Write `tests/layout/player_states.py`: the stored data for four Players (a running back, a quarterback with injuries, a defence, a Player with three games), the "longest" state and the unknown-Player state (design decisions 10 and 11).
- [x] 2.2 Write `site/next/player.html`, `player.js` (state, the address keys of design decision 1, loading, the two tabs and the three greyed-out tabs to come, the season picker, the unknown-Player message) and `player-text.js` with copy IDs from NX-868 (3.9, 3.9.1, 3.9.1.1, 3.9.13). New references carry `?v=__BUILD__`. Add `tests/layout/test_next_player.py` with `test_profile_page`, `test_profile_address`, `test_unknown_player` and `test_tabs_to_come`. Verify they pass.
- [x] 2.3 Add the top bar: name, facts line, Manager and Team Name, this week's status and slot, the medals (3.9.2, 3.9.2.2). Add `test_top_bar` and `test_medals`. Verify they pass.
- [x] 2.4 Add the photo and logo with the placeholder (3.9.2.1; design decision 8) and Find a Player on `players/names.json` (3.9.2.3). Add `test_photo_fallback` and `test_find_a_player`. Verify they pass.

## 3. Profile Tab Cards

- [x] 3.1 Write `player-cards.js` and `player.css` to the fit rules of design decision 11: Personal Details with the dash for a detail not stored (3.9.3, 3.9.3.1). Add `test_personal_details` and `test_detail_not_stored`. Verify they pass.
- [x] 3.2 Add Fantasy Ratings: the three groups, bars, tiers in words, the too-few-weeks state, the season without WPA and each "?" through the shared `help.js` (3.9.4 to 3.9.4.4). Add `test_fantasy_ratings`, `test_rating_tiers`, `test_ratings_too_few_weeks`, `test_ratings_without_wpa` and `test_ratings_explained`. Verify they pass.
- [x] 3.3 Add the Summary card and In a Sentence, one sentence a rule in `player-text.js` (3.9.5, 3.9.5.1). Add `test_summary_card` (ranks checked against the hub file) and `test_in_a_sentence`. Verify they pass. Give the owner the eleven sentences to review.
- [x] 3.4 Add Percentile Rankings for each position (3.9.6). Add `test_percentile_rankings` over a running back, a quarterback, a kicker and a defence. Verify it passes.
- [x] 3.5 Add Status and Health: the rows, the week grid, its key, the readout line and the focusable season rows (3.9.7, 3.9.7.1; design decision 5). Add `test_status_and_health` and `test_health_squares_named`. Verify they pass.
- [x] 3.6 Add the Stats card: the Seasons and Games views, a row for each Manager and for free agent weeks, and the phone rows with the tap-open stat line (3.9.8, 3.9.8.1, 3.9.8.2; design decision 6). Add `test_stats_card`, `test_stint_rows` and `test_stats_on_a_phone`. Verify they pass.

## 4. Game Log Tab

- [x] 4.1 Write `player-log.js`: the season's weeks with opponent, slot or roster state, points, stat line and WPA, the week-not-played rows, and the All Weeks, Regular Season and Playoffs filter kept in the address (3.9.9, 3.9.9.1, 3.9.9.2). Add `test_game_log`, `test_game_log_week_not_played` and `test_game_log_filter`. Verify they pass.

## 5. Phone Layout and Text Fit

- [x] 5.1 Lay the profile out below 700 px in the order of 3.9.10, with Personal Details behind its row. Add `test_profile_on_a_phone`. Verify it passes.
- [x] 5.2 Add `test_profile_text_fit` over the cases of design decision 11 (3.9.12), using `tests/layout/textfit.py`. Fix every finding in the stylesheet, not by exemption; list any `data-fit="over"` mark in `notes.md` with its reason. Verify it passes in Chromium, WebKit and Firefox.

## 6. Player Name Links

- [x] 6.1 Write a script that lists every place a Player's name is written on `/next/` (file, line, whether an id is at hand, whether it sits in a card that is a link). Save the list in `notes.md`.
- [x] 6.2 Run `python -X utf8 tools/requirements_impact.py 9.9` and `9.8`, and note in `notes.md` which listed requirements the links touch.
- [x] 6.3 Give `nameHtml` in `site/next/names.js` its link form (design decision 9) and pass the id at every place on the Players and History pages. Add `tests/layout/test_next_player_links.py` with `test_player_names_link` and `test_linked_names_fit` (9.9.10, 9.9.10.2). Verify they pass, and that `tests/layout/test_next_players.py` and the three History test files pass unchanged.
- [x] 6.4 Link the names on Home, Week and Season; turn each card that is a link into a stretched link with its names above it (design decision 9). Add `test_names_in_linked_cards` (9.9.10.1). Verify it passes, and that `test_next_home.py`, `test_next_week.py`, `test_next_week_final.py` and `test_next_season.py` pass unchanged.
- [x] 6.5 Link the Player named in each chart readout line on the Players page. Extend `test_player_names_link`. Verify it passes.

## 7. Controls, Copy and Checks

- [x] 7.1 Add the views (`next-player`, `next-player-log`, `next-player-defence`, `next-player-few-games`, `next-player-unknown`) and every control (tabs, season picker, the Game Log filter, Find a Player, each "?", the Stats view switch, the phone stat rows, the Personal Details row, the health season rows, Player name links) to `tests/layout/controls.py`. Run the layout and control checks for the new views.
- [x] 7.2 Run `python -X utf8 -m ffapp site-copy`, then `python -X utf8 -m pytest tests/test_site_copy.py tests/test_nomenclature.py tests/test_colour_contrast.py tests/test_next_site.py`. Ask the owner before any `--apply`.
- [x] 7.3 Run the two whole-site checks by name and verify both pass: `python -X utf8 -m pytest "tests/layout/test_accessibility.py::test_touch_targets_on_phones" "tests/layout/test_accessibility.py::test_accessibility_wcag_22_aa"`. List in `notes.md` any row where the name links only at 700 px and wider (design decision 9).
- [x] 7.4 Take pictures of both tabs at 390 and 1280 px for the four Players and the "longest" state, and set them beside boards R11-PlayerProfile and PH-Players for the owner. Record each departure from the boards in `notes.md` (design decisions 1, 3 and 6 are the planned ones).

## 8. Docs, Requirements and Run Time

- [x] 8.1 Write `docs/player-profile.md` and `tools/player_profile_diagram.py`, and register them with the new build and site files in `tests/test_feature_docs.py`.
- [x] 8.2 Update `docs/next-site.md` (the Player page, name links, `names.js`) and `docs/players-hub.md` (names link to the profile); redraw with `tools/next_site_diagram.py` and `tools/players_hub_diagram.py`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.
- [x] 8.3 Add the dated standard review of `player-profile` and redo the review of `next-site` in `openspec/inspection-checklist.md`; redraw with `python -X utf8 tools/requirements_diagram.py`.
- [x] 8.4 Run the full unit suite, `python -X utf8 -m pytest tests --ignore=tests/layout`, and every layout test for the `/next/` pages in Chromium, WebKit and Firefox. Verify all pass by exit code.
- [x] 8.5 Update the redesign roadmap page (next-players-b built; next-players-c added for League Journey, Against Managers and Compare) and republish it.
- [x] 8.6 Read how the Site deploy workflow splits the layout tests into shards and the test times of run 47867616933; rebalance by measured time, or add a ninth shard if balance alone leaves a shard over 20 minutes (9.4.3.2; design decision 12). Record the plan in `notes.md`.
- [x] 8.7 After the owner asks for the commit: commit, then verify `python -X utf8 -m pytest tests/test_requirements.py` passes and re-date any review it reports.
- [x] 8.8 After the push, read the Site deploy run: every job passed and every layout shard finished inside 20 minutes. Record the times in `notes.md`.

## 9. Owner Review, 2026-12-07

- [x] 9.1 Find a Player: the result list shows on top of the tabs and cards (the top bar no longer clips it).
- [x] 9.2 Stats: a season with two or more rows ends with a "Season total" row (3.9.8.3). Add `test_season_total_row`.
- [x] 9.3 Game Log: the week's rank at the position, from the build (3.9.9, 3.9.11.5). Extend `test_game_log` and `test_game_lines`.
- [x] 9.4 Cards in a row share the row's height.
- [x] 9.5 Honour icons: draw three choices for each of the eleven honours on the wireframe canvas (board R12-HonourIcons); build the owner's picks into the medals.
- [x] 9.6 Build the owner's picks (2026-12-07): crests for the Major awards, coins for the rest, 32 px; All-Rookie Team as a plain R; Championship MVP as a football with a star cut into it (`site/next/medals.js`). Extend `test_medals`.
- [x] 9.7 Season leads: the build writes the measures in which he led his position (3.9.11.8, `test_season_leads`); the Seasons view marks them blue and bold with a line under the table, and WAR is drawn like the other values (3.9.8.4, `test_season_leads_marked`).
