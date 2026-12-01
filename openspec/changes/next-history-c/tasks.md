# Tasks

## 1. Draft Grading (Backend)

- [x] 1.1 Run `python -X utf8 tools/requirements_impact.py` for 4.11.2, 4.11.2.1, 4.11.2.2, 4.11.2.2.1, 4.11.4, 4.14.1 and 1.6.7, and note in `notes.md` every requirement that traces to them.
- [x] 1.2 In `src/ffapp/draft.py`, set the rookie window to three seasons (4.11.2.1) and add the rookie expected WAR from the pick value groups, with a season in progress counted by its share of weeks played (4.11.2.4, 4.11.2.2.1; design.md decisions 1 and 2). Rookie picks take `slot_war`, `war_gap` and `hit_bust` from it (4.11.2); redraft keeps slot WAR (4.11.2.2). Add `rules.expected`. Update `test_grading_window`, `test_hit_and_bust_thresholds`, `test_slot_war` and `test_slot_war_scaled_in_season`, add `test_rookie_expected_war`, and verify `python -X utf8 -m pytest tests/test_draft.py` passes.
- [x] 1.3 Add each rookie pick's `track` (4.11.2.5) and `career` with own-roster WAR from the roster-WAR records (4.11.7; decision 3), and the file's `classes` (4.11.7.1). Add `test_record_by_season`, `test_career_record` and `test_draft_classes`. Verify they pass.
- [x] 1.4 Add the summary counts and total (4.11.4). Update `test_managers_summary`. Verify it passes.
- [x] 1.5 Run the trades export before the draft export in `src/ffapp/export.py` and give each traded pick its trade (4.11.8; decision 4). Add `test_traded_pick_names_its_trade`. Verify it passes, then run `python -X utf8 -m ffapp build` and check the counts against the explore (73 of 74 dynasty, 4 of 20 redraft); record them in `notes.md`.
- [x] 1.6 Check the old Draft tab (`site/draft.js`) still draws with the new file. Reword its method note in `site-copy.txt` for three seasons and expected WAR, and ask the owner before `python -m ffapp site-copy --apply`.
- [x] 1.7 Rewrite the Draft Grades section of `Calculations.txt` (window, expected WAR, record by season, career, classes, summary counts, traded pick's trade). Verify `python -X utf8 -m pytest tests/test_calculations_doc.py` passes.
- [x] 1.8 Compare the built rookie grades with the explore's `hit-bust-lines.csv`: the Hit and Bust counts after each season match (season 3: 18 hits, 28 busts before Unlucky). Record the result in `notes.md`.

## 2. Drafts Tab

- [x] 2.1 In `site/next/history.js`, make Drafts a tab of the page (4.14.1 as modified, 4.14.10): the `tab=drafts` state, the address keys of decision 6, and `loadDrafts()` (decision 11). Add the tab's slots and the `history-drafts.css` link (`?v=__BUILD__`) to `site/next/history.html`. Update `test_sub_tabs`. Verify it passes.
- [x] 2.2 Write `site/next/history-drafts-text.js` (copy IDs from NX-602) and `site/next/history-drafts.js` with the draft picker, the state rule (decision 5) and the board: the pick cell with the Manager band, ADP rank and Steal or Reach pill (4.14.10.1), the traded pick tag (4.14.10.1.1), the keeper cell (4.14.10.1.2), the before-games shading (4.14.10.2) the games-played shading, pills and figures (4.14.10.3) and the injury cross on every Unlucky pill (4.14.10.3.1). Write `tests/layout/test_next_history_drafts.py` with `test_drafts_tab`, `test_pick_cell`, `test_traded_pick_tag`, `test_keeper_cell`, `test_draft_before_games`, `test_draft_with_games` and `test_unlucky_pill`, reading expected values from the built `draft.json`. Add the before-games state to `tests/layout/history_states.py`. Verify they pass.
- [x] 2.3 Write `site/next/history-draft-charts.js` (decision 7) with the cell graph and add it to earlier rookie drafts (4.14.10.4). Add `test_cell_graph`. Verify it passes.
- [x] 2.4 Add the Board and Table switch and the Table with sortable columns (4.14.10.5; decision 4). Add `test_table_view`. Verify it passes.
- [x] 2.5 Add pick selection and the selected picks chart (4.14.10.6; decision 8) and the draft day against the result chart (4.14.10.7). Add `test_selected_picks_chart` and `test_day_against_result`. Verify they pass.
- [x] 2.6 Add Managers in the draft and the Manager filter (4.14.10.8, 4.14.10.8.1), the draft classes for dynasty (4.14.10.9), All Drafts for redraft (4.14.10.10) and Keeper Eligible (4.14.10.11). Add `test_managers_in_draft`, `test_manager_filter`, `test_draft_classes`, `test_all_drafts_redraft` and `test_keeper_eligible`. Verify they pass.
- [x] 2.7 Add the no-ADP and no-drafts states (4.14.10.15) with a no-drafts state in `history_states.py`. Add `test_drafts_without_grades`. Verify it passes.

## 3. Measures Explained

- [x] 3.1 Add the header explanations (4.14.10.12; decision 10). Add `test_draft_measures_explained`. Verify it passes.
- [x] 3.2 Write `site/next/drafts-graded.html` and `drafts-graded.js` in the `/next/` shell (4.14.10.12.1), with a copy ID on every heading and paragraph. Check it is kept out of search like the other `/next/` pages (`tests/test_next_site.py`). Add `test_graded_page`. Verify both pass.

## 4. Layout, Copy and Checks

- [x] 4.1 Write `site/next/history-drafts.css`: the 12-column board at 1000 px and wider, the phone map, picker and list below 700 px with 48 px rows (4.14.10.13; decision 9), token colours only. Fit Player names after each draw and on resize (4.14.10.14). Add `test_drafts_on_a_phone` and `test_draft_names_fit`. Verify they pass and that `python -X utf8 -m pytest tests/test_colour_contrast.py` passes, adding each new pairing (the Manager band's text, the pills, the chart lines).
- [x] 4.2 Add the views `next-history-drafts`, `next-history-drafts-redraft`, `next-history-drafts-earlier`, `next-history-drafts-table` and `next-drafts-graded`, and the controls (draft picker, Manager picker, Board and Table switch, a pick cell, a traded pick tag, a table header, a selection chip, Clear, a Managers row, a class row, the explanation buttons) to `tests/layout/controls.py`.
- [x] 4.3 Point the Season page's Draft card at the Drafts tab in `site/next/season.js` (1.6.7). Update `test_detail_cards` in `tests/layout/test_next_season.py`. Verify it passes.
- [x] 4.4 Run `python -X utf8 -m ffapp site-copy`, then `python -X utf8 -m pytest tests/test_site_copy.py tests/test_nomenclature.py`. Ask the owner before any `--apply`.
- [x] 4.5 Run the two whole-site checks by name and verify both pass: `python -X utf8 -m pytest "tests/layout/test_accessibility.py::test_touch_targets_on_phones" "tests/layout/test_accessibility.py::test_accessibility_wcag_22_aa"`.

## 5. Docs and Requirements

- [x] 5.1 Update `docs/draft.md` (the rookie grade, the new fields, where they show on `/next/`) and add a Drafts section to `docs/next-site.md`. Register the new site files for both docs in `tests/test_feature_docs.py`, and redraw with `python -X utf8 tools/draft_diagram.py` and `python -X utf8 tools/next_site_diagram.py`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.
- [x] 5.2 Redo the dated reviews of `league-draft`, `history-page` and `season-page` in `openspec/inspection-checklist.md`, and of any spec task 1.1 found tracing to a changed requirement. Redraw with `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.

## 6. Integration

- [x] 6.1 Run the full unit suite, `python -X utf8 -m pytest tests --ignore=tests/layout`, and the layout, accessibility and behaviour checks for the History and Season files at every width in Chromium, WebKit and Firefox. Verify all pass by exit code.
- [x] 6.2 Compare with the current site, by a script reading both pages: for the dynasty 2023 and redraft 2025 drafts, every pick's Manager, Player, Steal or Reach, WAR, slot or expected WAR and Hit, Bust or Unlucky match. Record the result in `notes.md`.
- [x] 6.3 List in `notes.md` any optimization a professional engineer would see, with its cost and benefit.

## 7. Owner Notes on the First Build

- [x] 7.1 Let the board take the window's width so twelve slots show without scrolling at 1000 px and wider, and keep the WAR and slot figures inside the cell (4.14.10.3). Label the scatter's ten furthest dots with pick number and Player, show the same on hover for the rest, and let both charts fill their sections (4.14.10.7). Draw Keeper Eligible as the current site's matrix of Managers by price round with position-coloured chips (4.14.10.11). Verified by `test_draft_with_games`, `test_day_against_result` and `test_keeper_eligible`.

- [x] 7.2 Owner's second notes: the old Draft tab's reworded note is approved (task 1.6); the whole card selects and deselects a pick, its button kept for keyboards (4.14.10.6); the build hands its WAR by roster records to the draft export (notes.md, optimization 1); only the board or the phone layout is drawn, redrawn when the width crosses 700 px (optimization 2). Verified by `test_selected_picks_chart`, `test_drafts_on_a_phone` and `tests/test_draft.py::test_export_uses_the_builds_roster_war`.

## Workflow follow-up

- Commit and push when the owner asks. Fetch and rebase first, and gate the push on the test exit codes, including task 4.5.
- Watch the deploy, then archive with spec sync: `league-draft`, `history-page` and `season-page` get their deltas.
- Update the roadmap artifact: 11 of 14 shipped, next-players next.
