# Tasks

## 1. All Trades Rows

- [x] 1.1 Add the balance helper (result in words and the bar, full at 8 WAR) to `site/next/history-trades.js` and draw two-sided rows as an exchange: a Manager at each end, assets with position pills, Initial WAR in blue or red. Verify with the new `test_trade_balance` (narrow win, even trade) in `tests/layout/test_next_history_trades.py`.
- [x] 1.2 Keep rows of three or more sides stacked with chips and no bar; update `test_all_trades_rows` for the changed row (Initial WAR colour, RB pill, three sides with chips) and verify it passes.
- [x] 1.3 Style the row in `site/next/history-trades.css` with existing tokens, stacking the sides under the bar below 700 px; verify `test_trades_layout` and `test_names_fit` pass at 360, 390, 414 and 440 px.
- [x] 1.4 Give the new text ("won by", "Even") copy IDs in `site/next/history-trades-text.js` and run `python -m ffapp site-copy`; verify the site-copy tests pass.

## 2. Trade Page Header

- [x] 2.1 Draw the two-sided header in `site/next/history-trade.js` as a scoreboard: names of 22 px or larger at each end, Initial WAR as the largest number, Full Chain WAR beneath, the result in words and the balance bar between, the Trade and Tree switch and the back link kept. Verify with the updated `test_trade_page` (two sides, bar full for the week 2, 2022 trade, back link keeps filters).
- [x] 2.2 Keep the chip header for three or more sides and add that case to `test_trade_page`; verify it passes.
- [x] 2.3 Stack the header below 760 px (sides side by side, words and bar beneath); verify `test_trades_layout` shows no sideways scrolling at 360 px.

## 3. Trade Tree Cards

- [x] 3.1 Head each later card with "with <Manager>", the week and season and the Initial WAR as the card's largest number, with an edge in that Manager's colour; keep the first card's outline. Verify with the new `test_tree_card_heads`.
- [x] 3.2 Head each column with the running total of Initial WAR to 2 decimals; verify with the new `test_tree_running_totals` (first column +8.34, second +8.24 on the week 2, 2022 tree).
- [x] 3.3 Rerun `test_desktop_tree`, `test_wide_tree`, `test_single_trade_tree`, `test_tree_takes_the_window` and `test_phone_tree`; verify the lines still run clear of cards and of each other and the phone tree is unchanged.
- [x] 3.4 Update `docs/trades.md` where it describes the row, header and tree cards, and redraw its diagram with `tools/trades_diagram.py`; verify `tests/test_feature_docs.py` passes.

## 4. Starter Marks

- [x] 4.1 In `site/next/week.js` give each starter mark one of three states from the row's status, and in `site/next/week.css` draw the ring, the pulsing dot and the tick in the position colour within the 8 px box. Verify with the new `test_starter_marks` (2 ticks, 2 pulsing dots, 4 rings) and the updated `test_card_parts`.
- [x] 4.2 Hold the pulse still under reduced motion with an explicit rule; verify with the new `test_starter_marks_hold_still_under_reduced_motion`.
- [x] 4.3 Check the position colours of the tick against the card at 3:1 in `tests/test_colour_contrast.py`, adding any pair not already listed; verify the test passes.

## 5. Recap Season Table

- [x] 5.1 Load `schedule.json` on the Week page for a finished week and pass the season's entry to the recap; verify a finished week still draws when the file is missing (played weeks only).
- [x] 5.2 In `site/next/week-recap.js` add a dashed cell naming the opponent for each later regular-season week, using the Season page's cell markup and a shared style rule; a playoff week's recap shows no dashed cells. Verify with the updated `test_season_table` (week 11: 11 shaded and 3 dashed; week 3: 3 shaded and 11 dashed).
- [x] 5.3 Verify `tests/layout/test_next_season.py::test_week_by_week` still passes after the style rule moves.

## 6. Requirements, Docs and Whole-Site Checks

- [x] 6.1 Update `docs/next-site.md` (Trades, Week cards, recap) and redraw its diagram with `tools/next_site_diagram.py`; verify `tests/test_feature_docs.py` passes.
- [x] 6.2 Register any new control in `tests/layout/controls.py` (none expected: the bar and marks are not controls) and confirm new script or stylesheet references carry `?v=__BUILD__`; verify the layout registry tests pass.
- [x] 6.3 Redo the dated reviews of `history-page` and `week-page` in `openspec/inspection-checklist.md` and redraw the requirements diagrams with `tools/requirements_diagram.py`; verify `tests/test_requirements.py` passes.
- [x] 6.4 Run `openspec validate next-design-pass --strict`; verify it reports the change valid.
- [x] 6.5 Run the whole unit suite and the whole layout check with `python -X utf8 tools/layout_run.py`, including the two whole-site accessibility tests; verify all pass and report the layout run's minutes.
- [x] 6.6 Look at All Trades, a trade page, a live week's cards and a week 3 recap at 1280 and 390 px beside the Design Pass Mockup; verify each matches the chosen variant.

## Workflow follow-up

- Commit, push and watch the deploy when the owner asks.
- Update and republish the roadmap artifact after each step.
- Archive the change with spec sync when the owner asks.
