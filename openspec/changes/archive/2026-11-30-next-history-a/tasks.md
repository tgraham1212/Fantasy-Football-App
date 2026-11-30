# Tasks

## 1. Records Export (Backend)

- [x] 1.1 In `src/ffapp/league_records.py`, add `players.season_war` and `players.career_war` per position (4.8.8, 4.8.8.1; design.md, decision 8), with the main holder and `others` from the roster WAR split. Let `records_export` take an optional `roster` argument and pass it from `src/ffapp/export.py`. Add `test_player_war_records` to `tests/test_league_records.py`: a split season, a free-agent season and the career sum. Verify `python -X utf8 -m pytest tests/test_league_records.py tests/test_export.py` passes.
- [x] 1.2 Add `manager_bests` (4.8.9): each user's best entry and league rank in the eight team lists and in best game, best season WAR and best bench game, from the full ranked candidates. Add `test_manager_bests`, covering a Manager outside the top 25 and ties sharing a rank. Verify the same tests pass.
- [x] 1.3 Update `Calculations.txt` section 23 (the WAR lists and Manager bests) and `docs/league-records.md`, and redraw with `python -X utf8 tools/league_records_diagram.py`. Run `python -X utf8 -m ffapp build`, check the dynasty values in the 4.8.8 scenarios, and revert any week 12 log entries the build appends to `data/games`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py tests/test_calculations_doc.py` passes.

## 2. History Page

- [x] 2.1 Replace the placeholder in `site/next/history.html` with the sub-tab strip and the section slots, linking `history.css`. Write `site/next/history.js`:
  - the address keys (decision 2) and the sub-tabs, with Trades and Drafts linking to the current site (4.14, 4.14.1);
  - loading `index.json`, the league export, `records.json`, `managers.json` and `schedule.json` through `onShell`;
  - redraws that keep the open rows, filters and scroll position.
- [x] 2.2 Write `site/next/history-overview.js`:
  - champion cards (4.14.2) and the season in progress card (4.14.2.1; decision 4);
  - all-time standings, with former Managers last and shared ranks (4.14.3 to 4.14.3.2);
  - league record cards linking to their categories (4.14.4);
  - most titles (4.14.4.1).
- [x] 2.3 Write the shared dialog and the former Manager card (4.14.5; decision 3): `manager=` in the address, opened from former Managers' names, with Escape, a click outside and the close button all closing it and returning focus.
- [x] 2.4 Write `site/next/history-records.js`:
  - the team lists (4.14.6) and Player lists with position chips (4.14.6.1);
  - row marks (4.14.6.2; decision 5);
  - the Top 25 dialog (4.14.6.3);
  - season and Manager filters with greyed bests (4.14.6.4, 4.14.6.4.1; decisions 6 and 7);
  - `cat=` scrolling and outlining (4.14.6.5);
  - lists that are never padded (4.14.7).
- [x] 2.5 Write the phone layout (H2): champion rows as expandable buttons (4.14.8.1), the five-column standings with a tap to open, and the Record Book picker with the top 10 and Show all 25 (4.14.8.2).
- [x] 2.6 Write `site/next/history-text.js` with every new string under copy IDs from NX-388, and `site/next/history.css`: the 12-column board at 1000 px, two columns from 700 px, one column below, 48 px targets, token colours only (4.14.8). Verify `python -X utf8 -m pytest tests/test_colour_contrast.py` passes, adding any new token pair.

## 3. Carried Links

- [x] 3.1 In `site/next/week-recap.js`, link the record line to `history.html?tab=records&cat=<key>` (2.12.7.4.1) and extend `test_record_band` in `tests/layout/test_next_week_final.py`.
- [x] 3.2 In `site/next/season.js`, link former Managers' names to `history.html?manager=<id>` (1.6.14 as modified) and update `test_former_managers` in `tests/layout/test_next_season.py`.

## 4. Copy

- [x] 4.1 Run `python -X utf8 -m ffapp site-copy`, then `python -X utf8 -m pytest tests/test_site_copy.py tests/test_nomenclature.py`. Ask the owner before any `--apply`.

## 5. Tests

- [x] 5.1 Write `tests/layout/history_states.py`. It serves the real built files, edited per state:
  - season in progress (now);
  - season complete (the export's season given a champion);
  - first season (one champion, short lists);
  - a record set in the latest finished week.
- [x] 5.2 Add the views `next-history`, `next-history-records`, `next-history-card` and `next-history-phone`, and the controls "next history sub-tab", "next history record filter", "next history top 25", "next history card", "next history champion row" and "next history category picker", to `tests/layout/controls.py`. Verify `python -X utf8 -m pytest tests/layout/test_layout.py -k next-history` passes.
- [x] 5.3 Write `tests/layout/test_next_history.py` with the test names in the spec's Verified by lines, checking the scenario values against the built dynasty files. Verify it passes.

## 6. Docs and Requirements

- [x] 6.1 Add a History section to `docs/next-site.md`, register the new files in `tests/test_feature_docs.py`, and redraw with `python -X utf8 tools/next_site_diagram.py`.
- [x] 6.2 Add the dated reviews to `openspec/inspection-checklist.md`: `history-page` (new), and `league-records`, `week-page` and `season-page` (redone). Redraw with `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py tests/test_feature_docs.py` passes.
- [x] 6.3 Run the full unit suite, `python -X utf8 -m pytest tests --ignore=tests/layout`, and the layout check for the History, Season and Week files at every width. Use `LAYOUT_SHARD` runs for the whole set if time allows.

## 7. Owner Notes on the First Build

- [x] 7.1 Champions oldest first on desktop (newest first on a phone); Top 25 opens at its first row; tags stay inside their rows; Career WAR swaps places with Best game on a bench (4.14.2, 4.14.6.1, 4.14.6.3).
- [x] 7.2 Replace `manager_bests` with `record-book.json` (4.8.9, 4.8.9.1; design.md, decisions 6 to 8), loaded only by the Record Book; filters fill each list and its Top 25 in rank order (4.14.6.4, 4.14.6.4.1). Update `tests/test_league_records.py` (`test_record_book_lists`), `tests/test_export.py`, the History tests and `tests/layout/history_states.py`.
- [x] 7.3 Update `Calculations.txt` section 23, `docs/league-records.md`, `docs/next-site.md` and the checklist reviews; redraw the diagrams; rerun the unit suite and the layout check.

## Workflow follow-up

- Commit and push when the owner asks. Fetch and rebase first, and gate the push on the test exit codes.
- Watch the deploy, then archive with spec sync. The new main spec is `history-page`. `league-records`, `week-page` and `season-page` get their deltas, with 1.6.14 replaced.
- Update the roadmap artifact: 9 of 13 shipped, next-history-b next, and both carried links closed.
