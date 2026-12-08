# Tasks

## 1. The Directory in the Configuration

- [x] 1.1 Run `python -X utf8 tools/requirements_impact.py 4.5` and `9.9.5`; note in `notes.md` the listed requirements the change touches. Verify by the note.
- [x] 1.2 In `src/ffapp/config.py`, read the top-level `managers:` block into `Config.managers` (name and colour for each Sleeper user id), with the checks of 4.5.13.3 and 4.5.13.4, and reject a `colours:` block under a league with a message pointing to the directory (design decision 1). Add `tests/test_manager_directory.py` with `test_directory_is_read`, `test_duplicate_names_rejected` and `test_invalid_entries_rejected`. Verify they pass.
- [x] 1.3 Move the colours and add the 16 names in `config/leagues.yaml` from the table in `design.md`, each line commented with its account name; remove both `colours:` blocks. Verify `python -X utf8 -m pytest tests/test_config.py tests/test_manager_directory.py` passes.

## 2. Names

- [x] 2.1 Give `Store` an optional map of user id to name; `read_users` returns the directory name as `display_name` and the account name as `sleeper_name`; pass the map where a store is opened in `cli.py` and `hot.py` (4.5; design decision 2). Add `test_directory_name_replaces_the_sleeper_name`. Verify it passes.
- [x] 2.2 List in `notes.md` every place the export copies a name out of a stored odds or ratings record, and route each through one helper that replaces the name by user id (4.5.13.1; design decision 3). Verify by the list and by task 2.4.
- [x] 2.3 Keep the Sleeper name in each Manager's entry of the Manager file (4.5.13.2). Add `test_sleeper_name_kept`. Verify it passes.
- [x] 2.4 Add `test_exports_carry_directory_names`: build the fixture league's site data with two accounts renamed and scan every written file for the two account names (design decision 5). Verify it passes.

## 3. Colours

- [x] 3.1 Read each Manager's colour from the directory in `src/ffapp/export.py`, and stop the build when two current Managers of a league share a slot or one has none (9.9.5, 9.9.5.2; design decision 4). Add `test_colours_distinct_within_a_league`; update `test_manager_colours_fixed_and_clear_of_blue_and_red` to read the directory. Verify both pass.

## 4. Build and Checks on the Real Data

- [x] 4.1 Run `python -X utf8 -m ffapp build`, then restore `data/odds` and `data/games` with `git checkout`. Scan every built file of both leagues for the 16 renamed account names and record the result in `notes.md`: none outside a `sleeper_name` field. Verify by the note.
- [x] 4.2 Compare each Manager's colour in the built league files before and after the change and record in `notes.md` that none changed. Verify by the note.
- [x] 4.3 Change the three layout test files that find a Manager by account name to the user id (`tests/layout/controls.py`, `test_next_history_trades.py`, `test_trades_page.py`; design decision 6). Verify each file's tests pass.
- [x] 4.4 Take pictures of Home, Season, the Players Standings and the History Overview at 390 and 1280 px, and of the current site's Managers page, for the owner. Verify by the pictures in the scratchpad.
- [ ] 4.5 Run the full unit suite, `python -X utf8 -m pytest tests --ignore=tests/layout`, and the whole layout check in Chromium, WebKit and Firefox. Verify all pass by exit code.
- [x] 4.6 Run the two whole-site checks by name and verify both pass: `python -X utf8 -m pytest "tests/layout/test_accessibility.py::test_touch_targets_on_phones" "tests/layout/test_accessibility.py::test_accessibility_wcag_22_aa"`.

## 5. Documents and Requirements

- [x] 5.1 Update `docs/next-site.md` (where Manager colours are set), the Managers feature document (how a Manager is named), `Calculations.txt` section 19 and the glossary (Manager directory); redraw any diagram `tests/test_feature_docs.py` reports. Verify `python -X utf8 -m pytest tests/test_feature_docs.py tests/test_calculations_doc.py` passes.
- [x] 5.2 Redo the dated standard reviews of `manager-history` and `next-site` in `openspec/inspection-checklist.md` and redraw with `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.
- [x] 5.3 Update the redesign roadmap page (the Manager directory added before next-managers; next-managers split into a, b and c) and republish it. Verify by the page's link.

## Workflow Follow-Up

- After the owner asks for the commit: commit, rerun `python -X utf8 -m pytest tests/test_requirements.py` and re-date any review it reports; fetch and rebase before the push.
- After the push, read the Site deploy run and confirm the live site shows the names.
- Archive with spec sync when the owner asks.
