# How the Trade Values Work

The Trades tab values every completed trade in a league: what each side's new assets did for the
Manager who got them, while they were on that team. It follows each side's assets into every later
trade the Manager made with them, ranks the Managers and draws each side's trade tree. Everything is
rebuilt from the stored records at every export, so values are live and nothing is frozen at the trade
date. "Calc N" means section N of `Calculations.txt`.

- **Code:**
  - `src/ffapp/trades.py`: asset lines, picks, Initial and Full Chain, trees, results, rankings,
    superlatives and the export.
  - `src/ffapp/moves.py`: the Moves card's move windows, with the trade detail the Trades tab reads
    (transaction ids, rosters, each pick's original roster, each Player's window and exit).
  - `src/ffapp/draft.py`: the round's mean slot WAR for an unused redraft pick.
  - `site/trades.js`: the tab; `site/league.js` adds it to the League sub-tab and its URL.
  - `site/next/history-trades.js` and `site/next/history-trade.js`: the Trades tab and the trade page of the redesign at `/next/`.
  - `site/next/tree-layout.js`: where each card and line of a trade tree goes, with no imports, so the page
    and the Node check below lay out a tree with the same code.
- **Runs:**
  - `python -m ffapp build`, and the export at the end of every cold run, write
    `site/data/<league>/trades.json`. See `docs/refresh-modes.md` for when cold runs happen.
- **Tests:**
  - `tests/test_trades.py`: asset WAR against the Moves card, lines, exits, picks, Initial and Full
    Chain, packages, trees, results, rankings, superlatives and the export.
  - `tests/layout/test_trades_page.py`: the tab in the browser, at desktop and phone widths.
  - `tests/js/tree_layout.test.mjs`: every trade tree of both leagues laid out by `site/next/tree-layout.js`
    and checked without a browser: no two cards overlap, no two lines share a stretch, no line runs
    behind a card, and lines into one card enter at least 10 px apart. Run with
    `node --test tests/js/tree_layout.test.mjs`; the site workflow runs it before the other tests, and
    `tests/test_tree_layout.py` runs it in the local pytest suite (it skips when Node is missing).

## Diagram

![How the trade values are made: sources, storage, calculations, the trades file and the tab that shows it](images/trades/diagram.svg)

Read it left to right. A solid box is a record, committed to git and kept forever. A dashed box is
rebuilt and never committed. The arrows in column 3 are the order of the calculations.

On desktop a tree line runs straight across when its card is level with the box it enters, and otherwise
turns in a lane of its own in the gap before that box, so no two lines share a stretch. Every tree of
both leagues is checked against that rule on each test run (`tests/js/tree_layout.test.mjs`).

Redraw it after changing a source, a stored path, a calculation or what the tab shows with
`python -X utf8 tools/trades_diagram.py`. Its wording must match this document.

## 1. Where the Data Comes From

| Source | What it gives the trade values | Fetched |
|---|---|---|
| Sleeper: transactions (Calc 21) | Every completed trade, add and drop, with the picks and FAAB that moved | Every cold run |
| Sleeper: matchups and drafts (Calc 19, 25) | Weekly rosters and Player points; each season's draft, its order and who took whom | Every cold run |
| Player WAR (Calc 16) | Each Player's weekly WAR | Built every cold run |
| Forecast (Calc 27) | The latest Forecast's finish order, for the next draft's pick thirds | Every cold run |

## 2. Where It Is Stored

| Data | Path | Tier |
|---|---|---|
| League records: transactions, matchups, rosters and drafts (Calc 21) | `data/leagues/<league>/<s>/` | Record |
| WAR files (Calc 16) | `data/war/<league>/<s>.json` | Record |
| The pick value model (Calc 27), read only | `data/pick-values/model.json` | Record, rebuilt by hand yearly |

No new record: the trade values are derived from these at every export.

## 3. How It Is Calculated

1. **Asset WAR and line (Calc 21, 28).** A Player got in a trade counts the WAR of his move window
   with that Manager, the window the Moves card values, so both always agree. His line is that
   window's seasons, games and points per game.
2. **Picks (Calc 28).** A pick the Manager still held at its draft counts as the Player drafted with
   it, from week 1 of that season. A pick traded on before its draft names the Player it became. A
   pick not used yet counts its pick value (dynasty, Calc 27) or its round's mean slot WAR (redraft,
   Calc 25).
3. **Initial and Full Chain (Calc 28).** Initial adds a side's asset WAR and unused-pick values. Full
   Chain adds the Initial of every distinct later side the Manager reached by trading those assets
   on, all the way down; a later trade fed by several assets of one chain counts once in it, and in
   full in every other chain.
4. **Results, rankings and trees (Calc 28).** A side wins when its Initial beats every other side's
   by 0.5 WAR or more; otherwise the trade is even. Managers are ranked by net Initial (their sides'
   Initial minus the mean of the other sides'), with net Full Chain beside it; each row carries its
   rank by net Initial, by net Full Chain (dynasty) and by number of trades, among the Managers with a
   trade. Each Manager's trade partners are listed with the trades between them, the Manager's record
   and the sum of the Manager's margins. Six superlatives name
   the most lopsided trade, the largest blockbuster, the longest tree, the biggest Full Chain, the
   most one-sided partners and the most frequent partners. Each side's tree lists its later sides in
   generations (the longest path from the root).

Redraft rosters reset each season, so redraft trades have no chains or trees.

## 4. What It Produces

| Output | Path | Tier |
|---|---|---|
| The trades file (Calc 28): trades newest first, each side by node with its assets, values, result and tree; rankings with ranks, trade partners, superlatives and Managers | `site/data/<league>/trades.json` | Rebuilt (derived data, deployed with the site) |

## 5. Where It Shows

| Page | What it shows | Reads |
|---|---|---|
| League: Trades | Rankings, the default (superlatives and the Managers table; a row opens that Manager's trades with each trade's net Initial and net Full Chain WAR), and History (Season and Manager filters; newest first, or by most Initial or Full Chain WAR); a trade's panel with its sides and asset cards, and the Tree view: group boxes from 768 px, an indented list that opens one "Traded for" at a time below that | `site/data/<league>/trades.json` |
| Managers: a club page's Trades tab at `/next/` ([manager-club-page.md](manager-club-page.md)) | One Manager's tiles with ranks, Trade Partners, Best Trades, Worst Trades and Every Trade, each row a link to the trade's page on History | `site/data/<league>/trades.json` |
| History: Trades at `/next/` ([next-site.md](next-site.md)) | Standout Trades (the superlatives), The Longest Tree, All Trades (Season and Manager filters; by date, Initial WAR, Full Chain WAR or tree length, either way), Trade Results (the Managers table); All Trades draws a two-sided trade as an exchange with the result in words over a balance bar (the side's `result` and `margin`; full at 8 WAR); a trade's own page with a scoreboard header (Initial WAR, Full Chain WAR, the same bar), its sides and asset cards, and the Tree view: cards joined by lines from 700 px, each later card edged in its trade partner's colour and each column headed by a running total of Initial WAR, branches that open under their asset below that; How Trades Are Scored | `site/data/<league>/trades.json` |

## Keeping This Document Current

Change this document, the diagram's generator and `Calculations.txt` section 28 together whenever a
source, a stored path, a trade value calculation or what the tab shows changes. The Moves card's
windows are section 21: a change there changes asset WAR here too.
