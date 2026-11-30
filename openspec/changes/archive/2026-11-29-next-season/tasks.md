# Tasks

## 1. Final Brackets per Season (Backend)

- [x] 1.1 Add `season_bracket()` to `src/ffapp/schedule_strength.py` (design.md, decision 5): the stored winners and losers brackets with seeds (final regular-season order), places, both teams' playoff-week points from the matchups, winners and byes, written as `seasons[year].playoffs` only once the final has a winner. Reuse `league_records.bracket_kinds`. Add `test_season_bracket` (dynasty 2024 shape, round 1 seeds 3 v 6 and 4 v 5 for every stored re-seeded season, no block for a season in progress) to `tests/test_schedule_strength.py`. Verify `python -X utf8 -m pytest tests/test_schedule_strength.py` passes.
- [x] 1.2 Note the `playoffs` block in `docs/strength-of-schedule.md` and redraw with `python -X utf8 tools/strength_of_schedule_diagram.py`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.

## 2. Shared Pieces

- [x] 2.1 Let `renderBracket` in `site/next/week-bracket.js` draw a game without a link when `ctx.hrefFor` returns null (decision 6). Verify `python -X utf8 -m pytest tests/layout/test_next_week_final.py` passes unchanged.

## 3. Season Page

- [x] 3.1 Replace the placeholder in `site/next/season.html` with the header (title, status line, season switch) and the section slots. Write `site/next/season.js`: read `season=`, load the league export, `schedule.json`, `preseason.json`, `managers.json` and `records.json` (and the playoff week files in the playoffs), pick `seasonState()` (decision 1), draw through `onShell`, and keep the scroll position, season and opened rows on a redraw (1.6, 1.6.1, 1.6.16).
- [x] 3.2 Write `site/next/season-tables.js` with `weekTable()` (own points from the opponent's cell, weekly ranks; decision 3) and the Standings: order (decision 2), columns, playoff cut, Form, Next 3 shading, the phone disclosure (1.6.2 to 1.6.2.3, 1.6.15.1).
- [x] 3.3 Draw Preseason to now with `movementChart` and the grade column, and the biggest-climb sentence (1.6.3, 1.6.3.1; decision 4). Draw Strength of Schedule with the link to the shown season on the current site (1.6.4).
- [x] 3.4 Draw Where each Manager finishes (seed 12 to 1, Playoffs, Bye, Semis, Final, Title, the bottom column) and Week by week (heat bands, win dot or loss ring, dashed opponent cells), with focusable cells and the phone readout (1.6.5, 1.6.6, 1.6.15.2; decision 8).
- [x] 3.5 Draw the Draft and Preseason cards with the current-site addresses (1.6.7).
- [x] 3.6 Draw the states: before the draft, after the draft, seeds locked (lock marks, first playoff opponent or Bye), playoffs (bracket band, Semis, Final and Title columns), season complete (final places, gold and silver rows, champion card, final bracket, records this season), past seasons without Forecast sections, former Managers in grey without links (1.6.8 to 1.6.14; decision 7).
- [x] 3.7 Write `site/next/season-text.js` with every new string under copy IDs from NX-296.
- [x] 3.8 Write `site/next/season.css`: the 12-column grid at 1000 px and wider, one column below 700 px, the phone disclosure and readout, 48 px touch targets, token colours only (1.6.15). Verify `python -X utf8 -m pytest tests/test_colour_contrast.py` passes, adding any new token pair.

## 4. Copy

- [x] 4.1 Run `python -X utf8 -m ffapp site-copy`, then `python -X utf8 -m pytest tests/test_site_copy.py tests/test_nomenclature.py`. Ask the owner before any `--apply`. Revert any week 12 log entries a local build appended to `data/games`.

## 5. Tests

- [x] 5.1 Write `tests/layout/season_states.py`: the real files edited per state (regular, preseason, locked, playoffs, complete, past, predraft), served by `install_season(page, state)` as `home_states.py` does.
- [x] 5.2 Add the views `next-season`, `next-season-preseason`, `next-season-playoffs`, `next-season-past` and `next-season-phone`, and the controls "next season switch", "next season standings row", "next season heat cell", "next season detail card" and "next season schedule link" to `tests/layout/controls.py`. Verify `python -X utf8 -m pytest tests/layout/test_layout.py -k next-season` passes.
- [x] 5.3 Write `tests/layout/test_next_season.py` with:
  - `test_season_page`;
  - `test_season_switch`;
  - `test_standings`;
  - `test_form`;
  - `test_next_three`;
  - `test_preseason_to_now`;
  - `test_strength_of_schedule`;
  - `test_seed_table`;
  - `test_week_by_week`;
  - `test_detail_cards`;
  - `test_before_the_draft`;
  - `test_preseason_state`;
  - `test_seeds_locked`;
  - `test_playoffs`;
  - `test_season_complete`;
  - `test_past_season`;
  - `test_past_bracket`;
  - `test_former_managers`;
  - `test_layout_by_width` (1280, 768 and 390 px, no sideways scroll at 360 px);
  - `test_phone_standings`;
  - `test_phone_heat_strips`;
  - `test_live_bundle_redraws_in_place`.

  Verify `python -X utf8 -m pytest tests/layout/test_next_season.py` passes.

## 6. Docs and Requirements

- [x] 6.1 Update `docs/next-site.md`: a Season section (states, sections, data sources, the opponent-cell rule). Register `site/next/season.js`, `season-tables.js` and `season-text.js` for it in `tests/test_feature_docs.py`, and redraw with `python -X utf8 tools/next_site_diagram.py`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.
- [x] 6.2 Add the dated reviews to `openspec/inspection-checklist.md`:
  - a new review for `season-page` (1.6 and children);
  - a redone review for `strength-of-schedule` (4.10.5 added).

  Re-inspect any row whose linked requirement gains a child (1, 1.2, 1.5, 4.10, 4.10.2, 4.10.3, 1.1.9, 1.3.7, 2.12.6.1, 9.9). Redraw with `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.

## 6a. Owner Notes After the First Build

- [x] 6a.1 Add `losers_title` to `simulate.summarize` (1.1.9.5), its test and `Calculations.txt` section 9. Show TB Title first in a toilet-bowl league's seed table; drop the bottom column (1.6.5, 1.6.5.1).
- [x] 6a.2 Order Preseason to now and Final Standings by the standings (1.6.3, 1.6.12). Mark gold, silver, bronze and toilet bowl rows (1.6.12.1).
- [x] 6a.3 In `week-bracket.js`, show meaningful games only, place the byes (seed 1 top, seed 2 bottom), and mark the 3rd place and toilet bowl winners (2.12.6.1.4 to 2.12.6.1.6).
- [x] 6a.4 Add `season_bests` to `records.json` (4.8.7), with `test_season_bests`, and list them in the summary (1.6.12.3).
- [x] 6a.5 Update the tests, docs (`next-site.md`, `league-records.md`, `simulation.md`), copy and checklist reviews for the above.

## 7. Full Check

- [x] 7.1 Run the unit suite and all eight layout shards. All must pass, with any timeout rerun alone, before the commit is offered.

## Workflow Follow-Up

- Commit and push when the owner asks, after a fetch and rebase.
- Watch the deploy, then archive with spec sync when the owner asks.
- Update the roadmap page after each step.
- Roadmap carry-over: `/next/` homes for the Draft, Preseason and Strength of Schedule detail pages before the cutover; former Managers' History links in next-history-a.
