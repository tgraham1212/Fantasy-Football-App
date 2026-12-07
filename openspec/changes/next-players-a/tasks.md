# Tasks

## 1. Hub Data (Build)

- [x] 1.1 Write `src/ffapp/players_hub.py`: the per-Player records with weekly points and spread (3.8.11, 3.8.11.1). Add `tests/test_players_hub.py` with `test_hub_file` and `test_spread`. Verify they pass.
- [x] 1.2 Add season WPA from the week files, empty for a season without them (3.8.11.2). Add `test_season_wpa`. Verify it passes.
- [x] 1.3 Add the MVP score for every Player through `awards.mvp_scores` (3.8.11.5; design decision 1). Add `test_mvp_score_matches_awards`. Verify it passes.
- [x] 1.4 Add the pickup lists from the Manager records (3.8.11.4) and the age curves from the stored bios (3.8.11.3). Add `test_pickup_lists` and `test_age_curves`. Verify they pass.
- [x] 1.5 Write the files from `src/ffapp/export.py` (`players/<season>.json`, `players/index.json`, the `players` index entry, `null` when nothing is built). Update `tests/test_export.py`. Run `python -X utf8 -m ffapp build` and verify the files exist for both leagues and every stored season.
- [x] 1.6 Check the built numbers against the board's script: for dynasty 2026 the first ten Players' WAR, points per game, MVP score and WPA match R11-PlayersHub to the shown decimals. Save the age curve points and the longest-value table as CSV files in the scratchpad for the owner, and record the result in `notes.md`.
- [x] 1.7 Add section 33, Players Hub Measures, to `Calculations.txt` and register `players_hub.py` in `tests/test_calculations_doc.py`. Add Spread and Age Curve to `openspec/glossary.md`. Verify `python -X utf8 -m pytest tests/test_calculations_doc.py` passes.

## 2. Shared List and Help Pieces

- [x] 2.1 Move `helpHtml` and its behaviour to `site/next/help.js`, and the picker, segmented buttons, sortable header and "show more" to `site/next/list.js`; move their styles to `shell.css` (design decision 7). Point `history-trades.js`, `history-trade.js` and `history-drafts.js` at them, with `?v=__BUILD__` on every new reference.
- [x] 2.2 Run `tests/layout/test_next_history.py`, `test_next_history_trades.py` and `test_next_history_drafts.py` unchanged, and the History controls in `test_layout.py`. Verify all pass by exit code.

## 3. Text Fit Test

- [x] 3.1 Write `tests/layout/textfit.py`: the browser script and the three assertions with their failure messages (design decision 6).
- [x] 3.2 Write `tests/layout/players_states.py` with the "longest" state and the no-data state (3.8.12), and prove the helper catches faults: three small test pages (text past its card, two texts overlapping, a clipped name) each fail their assertion. Add `test_textfit_catches_faults`. Verify it passes.

## 4. Page Shell and Awards

- [x] 4.1 Rewrite `site/next/players.html` and write `players.js` (state, the address keys of design decision 9, loading, the sub-tabs, the season picker, the no-data message) and `players-text.js` with copy IDs from NX-733 (3.8, 3.8.1, 3.8.1.1, 3.8.2, 3.8.12). Add `tests/layout/test_next_players.py` with `test_players_page`, `test_sub_tabs`, `test_one_page_when_wide`, `test_season_picker` and `test_no_hub_data`. Verify they pass.
- [x] 4.2 Write `players-awards.js` and the award styles in `players.css` to the fit rules of design decision 5: the five race cards, Lead or Winner, the not-given state (3.8.3, 3.8.3.1, 3.8.3.2). Add `test_award_race_cards`, `test_lead_or_winner` and `test_award_not_given`. Verify they pass.
- [x] 4.3 Add the Playoff Awards card and the Manager of the Year card (3.8.3.3, 3.8.3.4). Add `test_playoff_awards_card` and `test_manager_of_the_year_card`. Verify they pass.
- [x] 4.4 Add the First Team, Second Team and All-Rookie Team (3.8.4) and the phone award picker (3.8.3.5). Add `test_all_fantasy_teams` and `test_awards_on_a_phone`. Verify they pass.

## 5. Standings

- [x] 5.1 Write `players-standings.js` on the shared list: the columns, the WAR bar and the weekly strip (3.8.5), ten rows and Show 25 More (3.8.5.3). Add `test_player_standings` and `test_show_more`. Verify they pass.
- [x] 5.2 Add the filters and the name search (3.8.5.1), header sorting and the WAR or WPA switch (3.8.5.2), and the season without WPA (3.8.5.5). Add `test_standings_filters`, `test_standings_sorting` and `test_season_without_wpa`. Verify they pass.
- [x] 5.3 Add the "?" explanations (3.8.5.4) and the phone rows and pickers (3.8.5.6). Add `test_measures_explained` and `test_standings_on_a_phone`. Verify they pass.

## 6. Charts

- [x] 6.1 Write `players-charts.js`: What a Roster Spot Is Worth with the leading values in the key (3.8.6). Add `test_value_by_rank`. Verify it passes.
- [x] 6.2 Add Steady or Streaky with the label placement function and the dot note (3.8.7, 3.8.7.1). Add `test_steady_or_streaky` and `test_dots_name_their_player`. Verify they pass.
- [x] 6.3 Add Top Pickups (3.8.8) and Age Curves (3.8.9). Add `test_top_pickups` and `test_age_curves`. Verify they pass. Show the owner the age curves and ask whether the 8 game and 5 Player season limits stand.

## 7. Positions

- [x] 7.1 Write `players-positions.js`: the charts by position from `positions/<season>.json`, the replacement line, markers, offsets and the dot note (3.8.10, 3.8.10.1; design decision 8). Add `test_positions_charts` and `test_position_dot_note`. Verify they pass.
- [x] 7.2 Compare with the current site by a script reading both pages: for dynasty and redraft 2026, each position's Managers, dot counts and replacement level match. Record the result in `notes.md`.

## 8. Fit, Controls, Copy and Checks

- [x] 8.1 Add `test_text_inside_its_card`, `test_text_clear_of_other_text` and `test_text_shown_whole` over the cases of design decision 6 (3.8.13, 3.8.13.1, 3.8.13.2). Fix every finding in the stylesheet, not by exemption; list any `data-fit="over"` mark in `notes.md` with its reason. Verify they pass in Chromium, WebKit and Firefox.
- [x] 8.2 Add the views (`next-players`, `next-players-standings`, `next-players-charts`, `next-players-positions`, `next-players-earlier`, `next-players-redraft`) and every control (sub-tabs, season picker, award picker, filters, search box, sort headers, the switch, Show 25 More, each "?", chart dots) to `tests/layout/controls.py`. Verify `test_every_control_is_listed` and `test_control_keeps_the_layout` pass for them.
- [x] 8.3 Run `python -X utf8 -m ffapp site-copy`, then `python -X utf8 -m pytest tests/test_site_copy.py tests/test_nomenclature.py tests/test_colour_contrast.py tests/test_next_site.py`. Ask the owner before any `--apply`.
- [x] 8.4 Run the two whole-site checks by name and verify both pass: `python -X utf8 -m pytest "tests/layout/test_accessibility.py::test_touch_targets_on_phones" "tests/layout/test_accessibility.py::test_accessibility_wcag_22_aa"`.
- [x] 8.5 Take pictures of each sub-tab at 390 and 1280 px, with stored data and with the "longest" state, and set them beside boards R11-PlayersHub and PH-Players for the owner. Record each departure from the boards in `notes.md` (design decisions 2, 3 and 4 are the planned ones).

## 9. Docs and Requirements

- [x] 9.1 Write `docs/players-hub.md` and `tools/players_hub_diagram.py`, and register them with the new build and site files in `tests/test_feature_docs.py`. Add the Players section to `docs/next-site.md` and update "where it shows" in `docs/player-awards.md`; redraw with `tools/next_site_diagram.py` and `tools/player_awards_diagram.py`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.
- [ ] 9.2 Add the dated standard review of `players-page` to `openspec/inspection-checklist.md`, re-inspect any requirement the new ones trace to that the checks report (3.7, 4.15, 9.8, 9.9.6), and redraw with `python -X utf8 tools/requirements_diagram.py`. Commit, then verify `python -X utf8 -m pytest tests/test_requirements.py` passes.

## 10. Integration

- [x] 10.1 Run the full unit suite, `python -X utf8 -m pytest tests --ignore=tests/layout`, and every layout test for the Players and History files at every width in Chromium, WebKit and Firefox. Verify all pass by exit code.
- [x] 10.2 Update the redesign roadmap page (next-players-a built) and republish it.
- [ ] 10.3 After the push, read the Site deploy run: every job passed, and the longest layout shard finished inside 20 minutes (9.4.3.2). Record the shard times in `notes.md`.
