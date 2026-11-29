# Tasks

## 1. Season Table Data

- [x] 1.1 Add `season_table()` to `src/ffapp/recap.py` and a `season_table` key to each recap (design.md, decision 4). Add `test_season_table` to `tests/test_recap.py`. Add the season table to `Calculations.txt` section 29 and `docs/recap.md`, and redraw with `python -X utf8 tools/recap_diagram.py`. Verify `python -X utf8 -m pytest tests/test_recap.py tests/test_calculations_doc.py tests/test_feature_docs.py` passes.

- [x] 1.2 Add Player record awards to `src/ffapp/recap.py` (weekly-recap 2.13.3.4): positions from the league's lineup slots without flex, League record from the Player best games list as of the week, Season best from week 4, skipped when Best Player holds the same record. Add `test_player_record_awards`, the `player_record` text in `site/next/recap-text.js`, and the rule in `Calculations.txt` section 29 and `docs/recap.md`.

## 2. Recap on the Page

- [x] 2.1 Add `#week-recap` and `#week-bracket` to `site/next/week.html`. Make `site/next/week.js` set `body[data-kind]`, fetch the recap file on finished weeks (404 shows the "being written" line), and draw the recap only in the list view below 1000 px (decisions 1 and 2). Give new text copy IDs (NX-161 and on).
- [x] 2.2 Write `site/next/week-recap.js` with `renderRecap()`: lead, award cards with gold and silver tags, movement rows with the playoff cut, stories, the record line and the season table (blue to red heat) with its pinned Manager column (decision 3). Load it with `?v=__BUILD__`.
- [x] 2.3 Add the styles to `site/next/week.css`:
  - the finished-week layout at 1000 px and wider (results row sticky above a full-width game);
  - award cards in a 3 × 2 grid below 700 px;
  - the season table's scrolling box.

  Colours come only from tokens. Verify `python -X utf8 -m pytest tests/test_colour_contrast.py` passes, adding any new token pair (tag pills, season table shades) to it.

## 3. Playoff Brackets

- [x] 3.1 Write `site/next/week-bracket.js` with `renderBracket()`:
  - rounds as columns, byes, seeds;
  - scores or Forecast to reach the round;
  - Projected tags with pairing frequency, and place games;
  - the title line, or the gold champion card after the final;
  - links to each game;
  - the second bracket once its games exist (decision 5).

  Make `week.js` fetch the three playoff week files on a playoff week and route bracket links like card links.

## 4. Tests

- [x] 4.1 Add the `next-week-final` and `next-week-playoffs` views and the "next bracket games" control to `tests/layout/controls.py`, with the sticky results row in `regions`. Verify `python -X utf8 -m pytest tests/layout/test_layout.py -k "next-week-final or next-week-playoffs"` passes.
- [x] 4.2 Write `tests/layout/test_next_week_final.py` with:
  - `test_results_row_above_the_game`;
  - `test_recap_above_the_games`;
  - `test_recap_being_written`;
  - `test_award_cards_and_tags`;
  - `test_movement_chart`;
  - `test_record_band`;
  - `test_season_table` (including 360 px scrolling inside its box);
  - `test_championship_bracket`;
  - `test_bracket_game_opens_the_game`;
  - `test_title_line_and_champion`;
  - `test_second_bracket`.

  Verify `python -X utf8 -m pytest tests/layout/test_next_week_final.py tests/layout/test_next_week.py` passes.
- [x] 4.3 Run `python -X utf8 -m ffapp site-copy`, then `python -X utf8 -m pytest tests/test_site_copy.py tests/test_nomenclature.py`. Revert any week 12 log entries a local build appended to `data/games`.

## 5. Docs and Requirements

- [x] 5.1 Update `docs/next-site.md` (Week section: finished weeks, the recap, the results row, brackets). Register `site/next/week-recap.js` and `site/next/week-bracket.js` for it in `tests/test_feature_docs.py`, and redraw with `python -X utf8 tools/next_site_diagram.py`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.
- [x] 5.2 Redo the standard reviews of `week-page` and `weekly-recap` in `openspec/inspection-checklist.md` (2.12.3 changed; 2.12.6.1 to 2.12.6.1.3, 2.12.7 to 2.12.7.5 and 2.13.8 added). Re-inspect any row whose linked requirement gains a child (2.12.6, 9.9.7.1, 9.9.5, 9.9.8, 2.13.4, 2.13.5). Redraw with `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.

## 6. Full Check

- [x] 6.1 Run the unit suite and all eight layout shards. All must pass, with any timeout rerun alone, before the commit is offered.

## Workflow follow-up

- Commit and push when the owner asks, after a fetch and rebase.
- Watch the deploy, then archive with spec sync when the owner asks.
- Update the roadmap page after each step.
