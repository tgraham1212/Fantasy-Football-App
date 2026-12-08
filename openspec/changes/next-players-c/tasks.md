# Tasks

## 1. Journey and Record Data (Build)

- [x] 1.1 Write `src/ffapp/player_journey.py`: the stored events of every Player from the transactions, `draft.json`, `awards.json` and the titles, in the order of design decision 2 (3.9.11.9). Add `tests/test_player_journey.py` with `test_journey_events`. Verify it passes.
- [x] 1.2 List every roster change the stored events do not explain (the 67 off-season and 2 in-season dynasty cases of the probe first) in `notes.md`, with the Player, weeks and Managers; settle each kind and add any rule that explains a group to the build. Verify by the list in `notes.md` with a reason beside each kind.
- [x] 1.3 Add the stint walk and the unrecorded-change events `opening`, `joined` and `left`, and the redraft season-end rule (3.9.11.9.1; design decision 3). Add `test_journey_agrees_with_rosters` over every Player in both leagues, holding the count of unrecorded-change events for each league and kind at or below the measured one. Verify it passes and record the counts in `notes.md`.
- [x] 1.4 Add the winning bid and the number of other bidders to each claim (3.9.11.9.2) and the pick-acquired events from the pick's `trade` (3.9.11.9.3). Add `test_waiver_claim_detail` and `test_pick_traded_before_draft`. Verify they pass.
- [x] 1.5 Add the record against each Manager over Meaningful Games, reusing the game list of `league_records.py`: the games with their kind, the difference from his usual game and the team's result (3.9.11.10, 3.9.11.10.1; design decision 4). Add `test_record_against_managers` and `test_difference_from_usual` (the two-season case of the requirement). Verify they pass.
- [x] 1.5a Add the percentiles for season points, position rank and each stat total to each season in `player_profile.py` (3.9.11.11). Add `test_compare_percentiles` to `tests/test_player_profile.py`. Verify it passes.
- [x] 1.6 Add `test_points_against_agree_with_game_log` (3.9.11.10.2) and write `tools/player_profile_check.py`, which checks every Player of both built leagues game by game. Investigate each difference above 0.05 and record the cause in `notes.md`. Verify the test passes and the tool's report is in `notes.md`.
- [x] 1.7 Write both records into each profile file from `player_profile.py` and pass the trades export from `src/ffapp/export.py`. Update `tests/test_export.py` and `test_profile_files`. Run `python -X utf8 -m ffapp build`, then restore `data/odds` and `data/games` with `git checkout`. Verify the tests pass.
- [x] 1.8 Check the built files by script and record in `notes.md`: (a) total and largest file size against the 25 MB line of design decision 8; (b) Jahmyr Gibbs's dynasty journey equals board R11-PlayerProfile's five events plus his honours; (c) his points against each Manager equal the probe's table. Save a CSV of every Player's record against each Manager in the scratchpad for the owner.
- [x] 1.9 Add section 35, Player Journey and Record Against Managers, to `Calculations.txt` with the worked example of the difference from his usual game, extend section 34 with the three new percentiles, and register `player_journey.py` in `tests/test_calculations_doc.py`. Add Journey and Stint to `openspec/glossary.md`. Verify `python -X utf8 -m pytest tests/test_calculations_doc.py` passes.

## 2. Tabs, Address and League Journey

- [x] 2.1 Run `python -X utf8 tools/requirements_impact.py 3.9`, `3.9.1` and `3.9.13`; note in `notes.md` the listed requirements the change touches (3.9.10, 3.9.12 and the tab tests). Verify by the note.
- [x] 2.2 Add the states of design decision 9 to `tests/layout/player_states.py`. Verify by importing the module in a test run.
- [x] 2.3 In `player.js`, make the three tabs links, add `journey`, `against` and `compare` to `tab=`, add `sort=` and `vs=` with the dropping rules of design decision 1, and show the season picker on Profile and Game Log only; delete `T.soon` and the `is-soon` style (3.9, 3.9.1; 3.9.13 removed). Remove `test_tabs_to_come`; extend `test_profile_page` (five tabs open) and `test_profile_address` (the comparison scenario). Verify they pass.
- [x] 2.4 Write `site/next/player-journey.js` and its styles: season headings, one event a line with date, kind in words and Managers; links to the trade, the draft and the Season page; the bid line; medals on honours; the unrecorded-change lines; the no-events line (3.9.14 to 3.9.14.5). Text in `player-text.js` with copy IDs from NX-1112; new references carry `?v=__BUILD__`. Add `tests/layout/test_next_player_tabs.py` with `test_league_journey`, `test_journey_links`, `test_journey_claim_bid`, `test_journey_honours`, `test_journey_unrecorded_change` and `test_journey_without_events`. Verify they pass.
- [x] 2.5 Give the owner the wording of every event kind, one example each from the stored data, for review. Verify by the list in the reply.

## 3. Against Managers

- [x] 3.1 Write `site/next/player-against.js`: the table of design decision 5 with bars, the signed difference in the better or worse colour, the small-sample mark, and the never-started line (3.9.15, 3.9.15.3, 3.9.15.4). Add `test_against_managers`, `test_against_small_sample` and `test_against_without_starts`. Verify they pass.
- [x] 3.2 Add the sort buttons with `aria-sort` and `sort=` in the address (3.9.15.1) and the games behind each row (3.9.15.2). Add `test_against_sort` and `test_against_games`. Verify they pass.

## 4. Compare

- [x] 4.1 Write `site/next/player-compare.js`: three columns after board R13-ProfileTabs with the profile's Player in the middle, each under a picture, name, season and team; the groups Value, Scoring and Stats; a search in each empty outer column, limited to the comparison group and including the Player himself; the asking line; filling and emptying a column; `vs=` kept in the address by column (3.9.16, 3.9.16.1, 3.9.16.5, 3.9.16.6). Add `test_compare_tab`, `test_compare_groups`, `test_compare_add_remove` and `test_compare_empty`. Verify they pass.
- [x] 4.2 Add the season picker in each column, opening on the current season (3.9.16.2), the bar and bubble placed and coloured by percentile (3.9.16.8), the bold best value (3.9.16.3), the shared stat rows (3.9.16.4), the too-few-weeks state (3.9.16.7) and the could-not-load column (design decision 6). Add the bubble colour steps to `tests/test_colour_contrast.py`. Add `test_compare_seasons`, `test_compare_bubbles`, `test_compare_best_marked`, `test_compare_stat_rows` and `test_compare_too_few_weeks`; `test_compare_tab` checks each value against that Player's own file. Verify they pass.

## 5. Phone Layout and Text Fit

- [x] 5.1 Lay the three tabs out below 700 px (3.9.10.1 to 3.9.10.3; design decision 7). Add `test_journey_on_a_phone`, `test_against_on_a_phone` and `test_compare_on_a_phone`. Verify they pass.
- [x] 5.2 Extend `test_profile_text_fit` to the three tabs in the states of design decision 9 (3.9.12). Fix every finding in the stylesheet, not by exemption. Verify it passes in Chromium, WebKit and Firefox.

## 6. Controls, Copy and Checks

- [x] 6.1 Add the views (`next-player-journey`, `next-player-against`, `next-player-compare`) and every control (the three tabs, journey links, sort buttons, the rows that open, the Compare search, each season picker, each Remove button) to `tests/layout/controls.py`. Run the layout and control checks for the new views and verify they pass.
- [x] 6.2 Run `python -X utf8 -m ffapp site-copy`, then `python -X utf8 -m pytest tests/test_site_copy.py tests/test_nomenclature.py tests/test_colour_contrast.py tests/test_next_site.py`. Ask the owner before any `--apply`. Verify the tests pass.
- [x] 6.3 Run the two whole-site checks by name and verify both pass: `python -X utf8 -m pytest "tests/layout/test_accessibility.py::test_touch_targets_on_phones" "tests/layout/test_accessibility.py::test_accessibility_wcag_22_aa"`.
- [x] 6.4 Take pictures of the three tabs at 390 and 1280 px for a running back, a defence and the longest states, and set them beside board R13-ProfileTabs for the owner. Record each departure from the board in `notes.md`. Verify by the pictures in the scratchpad.

## 7. Docs, Requirements and Run Time

- [x] 7.1 Update `docs/player-profile.md` (the three tabs, `player_journey.py`, the reconciliation checks) and redraw with `tools/player_profile_diagram.py`; add the new files to `tests/test_feature_docs.py`; add the new scripts to `docs/next-site.md`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.
- [x] 7.2 Redo the dated standard review of `player-profile` in `openspec/inspection-checklist.md` and redraw with `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.
- [x] 7.3 Run the full unit suite, `python -X utf8 -m pytest tests --ignore=tests/layout`, and every layout test for the `/next/` pages in Chromium, WebKit and Firefox. Verify all pass by exit code.
- [x] 7.4 Run the whole layout check once with every duration printed and rewrite `tests/layout/weights.json` with `tools/layout_weights.py` (design decision 10). Verify `python -X utf8 -m pytest tests/test_layout_shards.py` passes and record the longest dealt shard in `notes.md`.
- [x] 7.5 Update the redesign roadmap page (next-players-c built) and republish it. Verify by the page's link.

## Workflow Follow-Up

- After the owner asks for the commit: commit, rerun `python -X utf8 -m pytest tests/test_requirements.py` and re-date any review it reports; fetch and rebase before the push.
- After the push, read the Site deploy run: every job passed and every layout shard finished inside 20 minutes; record the times in `notes.md`.
- Archive with spec sync when the owner asks. At the archive, list 3.9.13 (Tabs to come) in `openspec/retired-requirements.md`: the ID is not reused.
