# Proposal

## Why

Trades are the dynasty league's main event: 104 since 2022, and 13 in redraft. The Managers page's Moves card lists one Manager's trades with WAR for the Players got and given. Still, nothing shows which trades were won, who trades best, or what a trade turned into after the Players were flipped again. With drafts stored and rookie picks valued (change `rookie-pick-values`), every asset in a trade can now be followed and valued.

## What Changes

- **Trade values:**
  - **Asset WAR:** each traded asset counts the WAR it gave the Manager who got it while it sat on their roster. That's the Moves card's move window, so both always agree.
  - **Used picks:** a pick the Manager still held at its draft counts as the Player taken with it.
  - **Unused picks:** count their pick value. Dynasty uses `rookie-pick-values`; redraft uses the round's mean slot WAR from the Draft tab.
  - **Values are live:** they're rebuilt every run. No value is frozen at the trade date.
- **Initial and Full Chain:**
  - **Initial:** the sum of a side's asset WAR and unused-pick values.
  - **Full Chain:** Initial plus the Initial of every later trade side the Manager reached by trading those assets on, recursively.
  - **Packages:** a later trade fed by several chain assets gets full credit from each (confirmed by the owner after the build, 2026-11-28).
- **Exits:** each asset shows how it left: traded (to whom, when), dropped (when), or still on the roster. A pick traded away before its draft names the Player it became, his slot, and who drafted him.
- **Results and rankings:**
  - **Results:** a side wins a trade when its Initial beats the best other side by 0.5 WAR or more; otherwise the trade is even.
  - **Per Manager:** trades, record (W-L-Even), net Initial and net Full Chain.
  - **Superlatives:** most lopsided trade, largest blockbuster, longest tree, biggest Full Chain, most one-sided partners, most frequent partners.
- **Trade trees:** for each trade side, the tree of later trades the Manager made with what they got, and where each asset sits today.
- **Page:** a fifth League tab, "Trades", as in the canvas mockups (TradesHistory, TradesRankings, TradesTree, TradesPhone, TradesTreePhone).
  - **Views:** a History | Rankings toggle. History is the default, newest first, with Season and Manager filters.
  - **Trade panel:** picking a trade opens a panel below, with a Trade | Tree toggle. The URL names the trade.
  - **Trade view:** two sides with Initial and Full Chain. Each asset card shows:
    - name and position pill;
    - seasons on the team;
    - games played and points per game;
    - WAR;
    - the exit chip;
    - WAR season by season.

    Picks get round badges and their pick value, marked unresolved until used.
  - **Tree view:**
    - **Desktop:** one Manager at a time, in generation columns. Each trade's returned assets sit in a box outlined in the trade partner's colour, and the tree stays fully open.
    - **Phones:** an indented list that opens one card's "Traded for N" at a time.
  - **Colours:** Managers wear the site's own team colours, and former Managers are grey.
  - **Redraft:** History and Rankings only, with no Tree.
- **Docs:** a Calculations section, glossary terms, a feature doc with its diagram, and the requirement diagrams. Calc 21's note that picks carry no WAR is updated.

## Capabilities

### New Capabilities
- `league-trades`: trade values and the trades export. It covers:
  - asset WAR while held;
  - used and unused picks, including redraft picks;
  - Initial and Full Chain;
  - exits, and what a traded pick became;
  - the season and games line;
  - results, the Manager rankings and superlatives;
  - trees.
- `league-trades-page`: the League sub-tab's Trades tab. It covers:
  - the History | Rankings views and the filters;
  - the trade panel and its URL;
  - asset and pick cards;
  - the desktop and phone trees;
  - the Rankings view, Manager colours, redraft, phones, and the method note.

### Modified Capabilities
- None. The Moves card and its spec are unchanged; the trade values reuse its move windows.

## Impact

- **Code:**
  - New `src/ffapp/trades.py`: assets, windows, picks, exits, chains, trees, results, rankings and the export.
  - `src/ffapp/export.py`.
  - `site/index.html`, `site/league.js`, new `site/trades.js`, `site/styles.css`.
- **Data:** a derived `site/data/<league>/trades.json`, rebuilt each run. No new records.
- **Depends on:** `rookie-pick-values`, applied first, for dynasty pick values. Without the model, unused dynasty picks show "no pick value yet".
- **Tests:** unit tests for asset WAR, picks, chains, exits, results, rankings, trees and export; layout tests for the tab, both trees and phones; entries in `tests/layout/controls.py`; contrast checks for the partner chips and box outlines; copy IDs.
- **Docs:**
  - `Calculations.txt`: a new section 28, and section 21's pick note.
  - `openspec/glossary.md`: Initial WAR, Full Chain WAR, Trade tree.
  - New `docs/trades.md` and `tools/trades_diagram.py`.
  - `docs/league-records.md`, for the `site/league.js` routing.
