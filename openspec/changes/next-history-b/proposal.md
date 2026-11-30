# Proposal

## Why

History's Trades tab at `/next/` still opens the current site. The agreed boards (R8-Trades, R8-TradeTree, R8-States and PH-Trades) make it the place to answer "Trade Results, and what became of each one".

The owner decided (2026-11-30):
- **Split:** this change builds Trades. Drafts, and a `/next/` home for this season's draft, move to a new change, next-history-c. The Drafts tab keeps opening the current site until then.
- **All Trades:** season and Manager are the filters. Inside any combination, the list sorts by date, Initial WAR, Full Chain WAR or tree length, each ascending or descending.
- **Phone tree:** option T2 on board PH-Trades. A traded asset opens the trade it went into, right under it.
- **Explaining the measures:** captions are a threshold, not a ban. Headers come first, then a legend or hover text, then a link to a page that explains a complex measure. Trades gets short text on its headers and one "How Trades Are Scored" page, which also covers pick values as the current site's note does.

A check before proposing: an export of every completed trade from the stored Sleeper transactions, made without the app's code, matches `trades.json` on count (104 dynasty, 13 redraft), on every season's count and on the Managers of 115 of 117 trades. The other two are 2023 dynasty trades by a roster with no Manager in the stored roster file; the site credits them to DeekBurg, and that stays.

## What Changes

- **Trades tab.** `history.html?tab=trades` shows, top to bottom:
  - **Standout Trades:** Most lopsided, Blockbuster, Longest tree, Most one-sided and Most frequent, each opening its trade.
  - **The Longest Tree:** the league's longest trade tree as one column per step, each trade a small card with its partner, season and Initial WAR, linking to the full tree.
  - **All Trades:** every trade, with the filters and sorts above. This one list replaces the board's "Trades worth a look" and "Latest trades", which were the same trades in two fixed orders.
  - **Trade Results:** every Manager with trades, won–lost–even, and net Initial WAR and net Full Chain WAR as bars from the centre with the value in its own column.
- **One trade.** `history.html?tab=trades&trade=<id>` shows the trade's sides with their Won, Lost or Even result and Full Chain WAR, and a Trade and Tree switch.
  - **Trade view:** one card per asset with its position, WAR while held, how it left the roster and its WAR season by season.
  - **Tree view:** one side at a time. On desktop, a card per trade in columns by step, with a line from each traded asset to the trade it went into. On a phone, option T2.
  - **Picks:** a used pick names the Player drafted; a pick traded before its draft names the Player it became; a pick not yet used shows its pick value and reads as still open.
- **How Trades Are Scored.** A new `/next/` page explaining Initial WAR, Full Chain WAR, the 0.5 WAR even margin and how picks are valued, linking to "How Pick Values Work". The Initial WAR and Full Chain WAR headers carry a short explanation that opens on hover, focus or tap.
- **Redraft.** Three standout cards, no tree and no Full Chain WAR, because redraft rosters reset each season.
- **States** (R8-States): former Managers in grey, a three-team trade, picks not yet used, a filter with no trades, and a league with no trades.
- **Phone:** one column, rows of at least 48 px, names that wrap, no sideways scrolling.
- **Sub-tabs:** Trades becomes a tab of the page. Drafts still links to the current site.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `history-page`: requirement 4.14.1 changes (Trades is now a tab of the page; only Drafts links to the current site). New requirement 4.14.9 and its children cover the Trades tab, the All Trades list, the trade page with its Trade and Tree views, redraft, the measure explanations and the phone layout.

### Requirements This Redesign Replaces (recorded, not changed here)
The old site keeps its pages while it is live. On `/next/`, this change departs from the old **Trades tab** (league-trades-page 4.9.9 to 4.9.9.10):
- the Rankings and History views become one page;
- the trade opens at its own address instead of a panel below the list;
- the list gains the date and tree length sorts and a direction switch;
- the method note becomes header text and a page.

The trade values themselves (league-trades 4.13) are unchanged.

## Impact

- **Backend:** none. `trades.json` already holds every value the boards draw.
- **New site files:**
  - `site/next/history-trades.js`: the tab's four sections, filters and sorts;
  - `site/next/history-trade.js`: one trade, with the Trade view and both trees;
  - `site/next/history-trades-text.js`: copy, from NX-483;
  - `site/next/history-trades.css`;
  - `site/next/trades-scored.html`: How Trades Are Scored.
- **Changed site files:**
  - `site/next/history.js`: the Trades tab, its address keys and loading `trades.json` only when the tab opens;
  - `site/next/history.html`: slots for the tab and the stylesheet link.
- **Tests:**
  - new `tests/layout/test_next_history_trades.py`;
  - trade states in `tests/layout/history_states.py`;
  - Trades views and controls in `tests/layout/controls.py`;
  - `test_sub_tabs` in `tests/layout/test_next_history.py`.
- **Docs:**
  - `docs/next-site.md`: a Trades section and the corrected "later tabs" line, with its diagram redrawn;
  - `docs/trades.md`: where the values show on `/next/`, with its diagram redrawn.
- **Roadmap:** 14 changes; next-history-c follows this one.
- **Unchanged:** the old site, the trades export, `Calculations.txt`, the refresh schedule and the stored data.
- **Context budget:**
  - files read: about 55k tokens (`site/trades.js` for the tree line routing, `history.js`, `history-records.js` as the list pattern, `history.css`, `history_states.py`, `controls.py` around the next-history views, boards R8-Trades, R8-TradeTree and PH-Trades);
  - files written: about 50k.
