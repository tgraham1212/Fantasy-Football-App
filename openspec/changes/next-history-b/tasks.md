# Tasks

## 1. Trades Tab

- [x] 1.1 In `site/next/history.js`, make Trades a tab of the page (4.14.1 as modified, 4.14.9): the `tab=trades` state, the address keys of design.md decision 2, `loadTrades()` modelled on `loadBook()` (decision 11), and the Drafts tab still linking to the current site. Add the tab's slots and the `history-trades.css` link (`?v=__BUILD__`) to `site/next/history.html`. Update `test_sub_tabs` in `tests/layout/test_next_history.py` and verify it passes.
- [x] 1.2 Write `site/next/history-trades-text.js` (copy IDs from NX-483) and `site/next/history-trades.js` with Standout Trades (4.14.9.1), The Longest Tree (4.14.9.2) and Trade Results with bars and values in separate columns, former Managers in grey, and a row that sets the Manager filter (4.14.9.4, 4.14.9.4.1; decision 10). Write `tests/layout/test_next_history_trades.py` with `test_trades_tab`, `test_standout_cards`, `test_longest_tree` and `test_who_has_won`, reading expected values from the built `trades.json`. Verify they pass.
- [x] 1.3 Add All Trades to `history-trades.js`: rows with sides, assets, chips and the tree count (4.14.9.3), pick names (4.14.9.3.5; decision 8), the season and Manager filters with the empty line (4.14.9.3.1), the four sorts with direction and the value rule (4.14.9.3.2, 4.14.9.3.3; decision 5), and the first 10 or 5 rows with the show-all button (4.14.9.3.4). Add `test_all_trades_rows`, `test_trade_filters`, `test_trade_sorts` and `test_list_length`. Verify they pass.
- [x] 1.4 Add the redraft and empty states (4.14.9.6, 4.14.9.6.1). Add an empty-trades state and a redraft view to `tests/layout/history_states.py`, with `test_redraft_trades` and `test_no_trades`. Verify they pass.

## 2. Trade Page

- [x] 2.1 Write `site/next/history-trade.js` with the trade header, the link back that keeps the filters and sort, and the Trade and Tree switch (4.14.9.5, 4.14.9.5.4; decisions 2 and 3), then the Trade view with asset cards and season-by-season WAR (4.14.9.5.1) and the three kinds of pick (4.14.9.5.2; decision 8). Add `test_trade_page`, `test_trade_view` and `test_pick_assets`. Verify they pass.
- [x] 2.2 Add the Tree view with the side switch (4.14.9.5.3) and the desktop tree: cards in columns by step, lines from asset rows routed in free lanes as in `site/trades.js`, lines to a far column below the cards, and the scrolling box for wide trees (4.14.9.5.3.1, 4.14.9.5.3.2, 4.14.9.5.3.5; decision 6). Add `test_tree_view`, `test_desktop_tree` (line count and end points for the week 10, 2022 tree; no two lines sharing a stretch in the 15-trade tree) and `test_wide_tree`. Verify they pass.
- [x] 2.3 Add the phone tree (4.14.9.5.3.3, 4.14.9.5.3.4; decision 7): branches as 48 px buttons, closed at first, remembered across redraws, a trade reached twice drawn once. Add `test_phone_tree`. Verify it passes at 360 and 390 px.

## 3. Measures Explained

- [x] 3.1 Add the explanation buttons to the Initial WAR and Full Chain WAR headers (4.14.9.7; decision 9), opening on hover, focus and tap and closing on Escape. Add `test_measures_explained`. Verify it passes.
- [x] 3.2 Write `site/next/trades-scored.html` in the `/next/` shell (4.14.9.7.1; decision 9), with copy IDs on every paragraph and heading, a link to `../pick-values.html` and a link back to the shown league's Trades tab. Link to it from the Trades tab and the trade page. Check the page is kept out of search like the other `/next/` pages (`tests/test_next_site.py`). Add `test_scored_page`. Verify both pass.

## 4. Layout, Copy and Checks

- [x] 4.1 Write `site/next/history-trades.css`: the board's grid at 1000 px and wider, one column below 700 px, 48 px targets, the rankings without bars on a phone, token colours only (4.14.9.8, 4.14.9.8.1). Fit Player names with `fitNames` after each draw and on resize (4.14.9.9). Add `test_trades_layout` and `test_names_fit`. Verify they pass and that `python -X utf8 -m pytest tests/test_colour_contrast.py` passes, adding any new token pair.
- [x] 4.2 Add the views `next-history-trades`, `next-history-trades-redraft`, `next-history-trade`, `next-history-tree` and `next-trades-scored`, and the controls for the season and Manager pickers, the sort buttons and picker, the direction button, show all, a trade row, a standout card, a rankings row, the Trade and Tree switch, the side switch, a tree branch and the explanation buttons, to `tests/layout/controls.py`. Verify `python -X utf8 -m pytest tests/layout/test_layout.py tests/layout/test_accessibility.py -k "next-history or next-trades"` passes.
- [x] 4.3 Run `python -X utf8 -m ffapp site-copy`, then `python -X utf8 -m pytest tests/test_site_copy.py tests/test_nomenclature.py`. Ask the owner before any `--apply`.

## 5. Docs and Requirements

- [x] 5.1 Add a Trades section to `docs/next-site.md` and correct its "later tabs" line (Drafts opens the current site until next-history-c). Add where the values show on `/next/` to `docs/trades.md`. Register the new site files for both docs in `tests/test_feature_docs.py`, and redraw with `python -X utf8 tools/next_site_diagram.py` and `python -X utf8 tools/trades_diagram.py`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.
- [x] 5.2 Redo the dated review of `history-page` in `openspec/inspection-checklist.md` (4.14.1 modified; 4.14.9 and its children new), redraw with `python -X utf8 tools/requirements_diagram.py`, and verify `python -X utf8 -m pytest tests/test_requirements.py` passes. `tools/requirements_impact.py 4.14.1` lists no requirement tracing to 4.14.1, so no other spec needs a re-review.

## 6. Integration

- [x] 6.1 Run the full unit suite, `python -X utf8 -m pytest tests --ignore=tests/layout`, and the layout, accessibility and behaviour checks for the History files at every width in Chromium, WebKit and Firefox. Verify all pass. (No rebuild: the trades export did not change; see notes.md.)
- [x] 6.2 Compare five trades against the current site (the week 10, 2022 trade, the week 2, 2022 trade, the three-team trade, one with a pick not yet used, one redraft trade): sides, results, Initial WAR and Full Chain WAR match. Done by a script reading both pages; the result is in `notes.md`.

## 7. Owner Notes on the First Build

- [x] 7.1 Centre the Trade and Tree switch (4.14.9.5); draw the Trade view as one table with rows of one height and shared season columns (4.14.9.5.1; design.md, decision 12); show a tree for a side with nothing traded on (4.14.9.5.3.6); let the tree's section take the window's width (4.14.9.5.3.7); put the side switch where the tree's heading was; rename the rankings section Trade Results (4.14.9.4). Verified by `test_trade_page`, `test_trade_view`, `test_single_trade_tree`, `test_tree_takes_the_window`, `test_tree_view` and `test_trades_tab`.
- [x] 7.2 Skip the second page load for the unchanged state in `install_history` (`tests/layout/history_states.py`). Verified by the History tests passing.
- [x] 7.3 Update `docs/next-site.md`, the copy file, the checklist review and the diagrams for 7.1; rerun the unit suite and the History checks.

## Workflow follow-up

- Commit and push when the owner asks. Fetch and rebase first, and gate the push on the test exit codes.
- Watch the deploy, then archive with spec sync: `history-page` gets its delta, with 4.14.1 replaced.
- Update the roadmap artifact: 10 of 14 shipped, next-history-c next.
