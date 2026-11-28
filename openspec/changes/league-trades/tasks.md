# Tasks

## 1. Trade Values

- [x] 1.1 Extend `league_moves` trade sides in `src/ffapp/moves.py` with `tx`, `roster_id`, picks' `from_roster`, and per got Player an `exit` and a `line` (seasons, games, points per game from matchup `players_points` over the window's played weeks). Keep every existing field unchanged. Verify with `test_asset_war_matches_moves` and `test_asset_line` in a new `tests/test_trades.py`, plus a check that the Moves export is identical before and after (4.13.1, 4.13.5).
- [x] 1.2 Exits: the first later transaction that removes the Player from that Manager (traded to / dropped / on roster / gone). Verify with `test_asset_exit`, including the Lamb to Gixxersean1 2023 wk 1 case (4.13.4).
- [x] 1.3 In a new `src/ffapp/trades.py`, picks:
  - a used pick resolves to the drafted Player's window from week 1 of the draft season;
  - a pick traded before its draft carries `became {player, slot, by}`;
  - an unused dynasty pick gets `pick_value(...)` with basis;
  - an unused redraft pick gets the round's mean slot WAR;
  - with no model, unused dynasty picks carry `value: null`, count 0 and are flagged.

  Verify with `test_used_pick_counts_as_player`, `test_pick_became`, `test_unused_pick_value` and `test_unused_redraft_pick` (4.13.1.1, 4.13.1.2, 4.13.1.3, 4.13.4.1).
- [x] 1.4 Initial WAR per side, and Full Chain by depth-first walk with a visited set per root. Verify with `test_initial_war` (Sep 21, 2022: +8.28), `test_full_chain_war` (+14.01 over 15 sides) and `test_package_counts_once_per_chain`. If the reused move windows change these spike figures, update the scenarios to the computed values and note why (4.13.2, 4.13.3, 4.13.3.1).
- [x] 1.5 Trees as node references with `gen` (longest path) and `parents`. Verify with `test_trade_tree` (the Collins node once, two parents) (4.13.9).
- [x] 1.6 Results (even within 0.5), Manager rankings (trades, W-L-Even, net Initial, net Full Chain) and the six superlatives. Verify with `test_trade_result`, `test_manager_rankings` and `test_superlatives` (4.13.6, 4.13.7, 4.13.8).
- [x] 1.7 Export `site/data/<league>/trades.json` from `src/ffapp/export.py` (trades newest first, nodes, rankings, superlatives, managers with colour index or former, `pick_values_built`), then run `python -m ffapp build`. Verify with `test_export_writes_trades_file` (4.13).

## 2. Trades Tab

- [x] 2.1 Add the fifth `#lg-tabs` button "Trades" and the routes `#<league>/league/trades[/rankings|/<tx>[/tree/<uid>]]` in `site/league.js`. Load `trades.json` in `site/app.js` and expose `ownerColor` to the League tabs. Create `site/trades.js` (`?v=__BUILD__`). Register controls in `tests/layout/controls.py`. Verify with `test_trades_tab_opens_on_history` and `test_view_toggle` in a new `tests/layout/test_trades_page.py` (4.9.9, 4.9.9.1).
- [x] 2.2 The Season and Manager filters, and History rows (date and week, each side's crest, Manager, assets, Initial, Full Chain, won-by or even). Verify with `test_filters` and `test_history_rows` (4.9.9.2, 4.9.9.3).
- [x] 2.3 The trade panel with the Trade | Tree toggle and URL. Side headers with INITIAL | FULL CHAIN. Asset cards: headshot, name and position pill, seasons, GP · PPG, WAR, exit chip in the partner's colour, season-by-season expander. Verify with `test_trade_panel_and_url` and `test_trade_sides` (4.9.9.4, 4.9.9.4.1).
- [x] 2.4 Pick cards: R1/R2/R3 badge; used pick with its Player; unused with third, basis, "pick value" and Unresolved; traded on before its draft with "Became …, pick N.NN, drafted by …" and a tooltip. Verify with `test_pick_cards` (4.9.9.4.2).
- [x] 2.5 The Tree view: Manager toggle, totals, "Still on the team today" strip, partner legend. Desktop group boxes in generation columns, outlined in the partner's colour, lines in the colour of the Manager each asset went to, fully open, in a sideways-scrolling box. Verify with `test_tree_view` and `test_desktop_tree_boxes` (4.9.9.5, 4.9.9.5.1).
- [x] 2.6 The phone tree: indented nested lists, each traded-on card with a "Traded for N" `<button aria-expanded>` (44 px) and a darker outline. A package shown again names the branch that holds it. Verify with `test_phone_tree_collapses` (4.9.9.5.2).
- [x] 2.7 The Rankings view: superlative cards that open their trade, and the sortable Managers table with net bars. Verify with `test_rankings_view` (4.9.9.6).
- [x] 2.8 Manager colours from `ownerColor` (former Managers grey); chip and box outline contrast pairs in `tests/test_colour_contrast.py` (3:1 non-text, both modes, lightness-only fixes). Verify with `test_manager_colours` (4.9.9.7).
- [x] 2.9 Redraft: no Tree toggle. Verify with `test_redraft_has_no_tree` (4.9.9.8).
- [x] 2.10 The method note with copy IDs (Initial, Full Chain, the 0.5 even margin, pick values, link to "How Pick Values Work"), then `python -X utf8 -m ffapp site-copy`. Ask the owner before `--apply`. Verify with `test_method_note` and `pytest tests/test_site_copy.py` (4.9.9.10).
- [x] 2.11 Phone layout: sides stack, names follow `fitNames`, nothing overlaps a value. Verify with `test_phone_layout` at 360, 390, 414 and 440 px, and the layout check in Chromium, WebKit and Firefox with axe-core clean in both modes (4.9.9.9).

## 2b. Owner Review (2026-11-28)

- [x] 2.12 Unused pick wording "Early 2nd (forecast)", not "Early third"; a History row column per side (three-team trade); a two-partner tree box header that wraps. Verify with `test_pick_cards` and `test_history_rows` (4.9.9.3, 4.9.9.4.2).
- [x] 2.13 Tree lines straight when level with their box, else in a lane of their own; several lines into one box enter apart. Verify with `test_tree_lines_never_overlap` (4.9.9.5.1.1).
- [x] 2.14 Rankings the default view and the left button; History at `/history`. Verify with `test_trades_tab_opens_on_rankings` and `test_view_toggle` (4.9.9, 4.9.9.1).
- [x] 2.15 History order: Newest first, Most Initial WAR, Most Full Chain WAR. Verify with `test_history_order` (4.9.9.2.1).
- [x] 2.16 A Rankings row opens that Manager's trades (date, partner, net Initial and net Full Chain with bars). Verify with `test_manager_trades` (4.9.9.6.1).

- [x] 2.17 The History list stops at 680 px (72% of short windows) and scrolls in its box; the Tree view spans the window less about 24 px a side; a Manager's trades are rows of the Rankings table (week and season under Manager, partner under Trades and Record, bars under their columns). Verify with `test_history_scrolls_in_its_box`, `test_tree_takes_the_window_width` and `test_manager_trades` (4.9.9.3.1, 4.9.9.5.1.2, 4.9.9.6.1).

## 3. Docs

- [x] 3.1 `Calculations.txt` section 28 "Trade Values" (asset WAR, picks, Initial, Full Chain, packages, exits, results, rankings, superlatives). Update section 21's "Picks get no WAR" note to point to section 28. Register `trades.py` in `tests/test_calculations_doc.py`. Add the glossary terms Initial WAR, Full Chain WAR and Trade tree. Verify with `pytest tests/test_calculations_doc.py tests/test_requirements.py`.
- [x] 3.2 Write `docs/trades.md` and `tools/trades_diagram.py`, and register them in `tests/test_feature_docs.py` for `src/ffapp/trades.py` and `site/trades.js`. Update `docs/league-records.md` for the `site/league.js` routing. Verify with `pytest tests/test_feature_docs.py`.

## 4. Requirements and Final Checks

- [x] 4.1 Redraw the requirement diagrams and confirm `pytest tests/test_requirements.py` reports no findings for 4.13.x and 4.9.9.x.
- [x] 4.2 Run the full suite and a local build, then check the Trades tab in the browser at 1280, 768 and 360 px against the canvas mockups (TradesHistory, TradesRankings, TradesTree, TradesPhone, TradesTreePhone).
- [x] 4.3 Report to the owner the rankings, the superlatives and the range of net Full Chain, for the package-credit review.

## Workflow follow-up

- Apply after `rookie-pick-values`.
- At archive: sync the specs, and add standard reviews for `league-trades` and `league-trades-page` (owner's approval).
- Commit, push and archive only when the owner asks.
