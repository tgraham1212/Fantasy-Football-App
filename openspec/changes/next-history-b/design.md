# Design

## Context

See proposal.md for why. What shapes the approach:

- **`trades.json`** (`src/ffapp/trades.py`, league-trades 4.13) already holds everything the boards draw. Dynasty is about 324 kB (104 trades, 209 sides); redraft is 32 kB (13 trades).
  - `trades`: one entry per trade with its date, week, season and the IDs of its sides.
  - `nodes`: one entry per side, with its assets, Initial WAR, Full Chain WAR, result, tree and tree size. Each tree entry has its step (`gen`) and its parents as (side ID, asset index) pairs. A traded asset names the side it went into (`next`).
  - `rankings` and `superlatives`: ready to draw.
  - Redraft has no trees, no Full Chain WAR and only three superlatives.
- **History's page pattern** is set by next-history-a: `history.js` owns the address, the sub-tabs, loading and redraws; each tab's HTML comes from its own module; copy sits in a text module; a file needed by one tab loads when that tab opens (`record-book.json`).
- **The address keys `season` and `mgr`** already mean the Record Book's filters. `manager` opens the former Manager card.
- **The current site's tree** (`site/trades.js`) already routes lines between cards without overlaps. It is the reference for the desktop tree's line routing.
- **Feature docs affected:** `docs/next-site.md` and `docs/trades.md`.

## Goals / Non-Goals

**Goals:**
- Build the Trades tab and the trade page from `trades.json` as it is.
- Keep every choice in the address, so the Manager page (next-managers) can link to a Manager's trades and any trade can be shared.
- Keep the page's first load light: Overview never fetches the trades file.

**Non-Goals:**
- No change to the trades export, its calculations or `Calculations.txt`.
- No Drafts tab and no `/next/` home for this season's draft (next-history-c).
- No Pick Values page on `/next/` (next-players). The new page links to the current "How Pick Values Work".
- No change to the old site's Trades tab or its spec.

## Decisions

### 1. One list replaces "Trades worth a look" and "Latest trades"

The board drew two lists: five trades by most WAR moved, and the five newest. With the owner's filters and four sorts, both are the same list in two orders. All Trades sits where "Trades worth a look" sat, full width, opening on date descending (the latest trades).

- **Dropped from the board:** the "Most WAR moved" and "Changed most later" orders. The owner chose date, Initial WAR, Full Chain WAR and tree length.
- **Alternative considered:** keep "Latest trades" as a second short list. Rejected: it would repeat the first rows of All Trades.

### 2. Address keys

| Key | Values | Default (left out of the address) |
|---|---|---|
| `tab` | `trades` | Overview |
| `season` | a season | all |
| `mgr` | a Manager's ID | all |
| `sort` | `date`, `initial`, `chain`, `tree` | `date` |
| `dir` | `asc`, `desc` | `desc` |
| `all` | `1` | first 10 (5 on a phone) |
| `trade` | a trade's ID | the tab |
| `view` | `trade`, `tree` | `trade` |
| `side` | a Manager's ID | first side |

- `season` and `mgr` keep the meaning they have on the Record Book. Switching sub-tabs already clears them.
- Opening a trade pushes a history entry, so the browser's Back returns to the list where it was. Filters and sorts replace the entry.
- The link back from a trade keeps `season`, `mgr`, `sort` and `dir`.

### 3. The trade is a state of the History page, not its own file

`trade=` swaps the tab's four sections for the trade. This reuses the shell, the league switch, the loaded file and the redraw handling.

- **Alternative considered:** a separate `trade.html`. Rejected: a second page would fetch and parse the 324 kB file again on every trade opened from the list.

### 4. Modules

- `history-trades.js`: Standout Trades, The Longest Tree, All Trades (filter, sort, rows) and Trade Results. It exports the pure functions the tests use: the filtered and sorted trade IDs for a set of choices.
- `history-trade.js`: the trade page: header, Trade view, desktop tree and phone tree.
- `history-trades-text.js`: copy from NX-483.
- `history-trades.css`: loaded by `history.html` beside `history.css`.
- `trades-scored.js`: sets the page's link back to the shown league's Trades tab.
- `history.js`: gains the tab, the address keys, the event wiring and `loadTrades()`, modelled on `loadBook()`.

Both new modules are imported by `history.js` with `?v=__BUILD__`.

### 5. Sorting

Each trade gets one value per sort:

- **Date:** its timestamp.
- **Initial WAR, Full Chain WAR:** the picked Manager's side; with no Manager picked, the highest side (4.14.9.3.3).
- **Tree length:** the picked Manager's tree size; with no Manager picked, the largest side's.

Ties go to the newer trade. A missing value (redraft has no Full Chain WAR) never arises, because redraft hides those sorts.

On desktop the sort is four buttons plus a direction button. On a phone it is a picker plus a direction button, both 48 px (board PH-Trades). The direction button names the order it shows ("Highest first", "Newest first") and its label names the switch.

### 6. Desktop tree

Cards sit in columns by `gen`. Each card is 300 px wide with a 52 px header and 48 px asset rows, 100 px apart, so three steps fit the page column at 1280 px and a line's ends can be computed from the data without measuring the page. (The board drew 330 px cards on a wider page.)

- A line leaves the right edge of the traded asset's row and enters the left edge of the card it went into, from the tree entry's `parents`.
- Lines are one SVG behind the cards. A line runs straight when its two ends are level, and otherwise turns in a lane of the gap that no other line in that gap uses: the current site's rule (league-trades-page 4.9.9.5.1.1), ported from `site/trades.js`.
- A line to a card more than one column on drops to a level of its own below all the cards and comes back up in the last gap, so it never runs behind the columns between (4.14.9.5.3.5). Found during apply: the current site's routing let such a line run behind a card and merge with another line into the same trade.
- In the tree's cards an asset's second line is shortened ("2024 3rd", "No games here"), because the exit chip beside it already says Traded or Dropped.
- The tree's section breaks out of the page column to the window's width less 32 px a side, and its box scrolls sideways when the tree is still wider (4.14.9.5.3.2, 4.14.9.5.3.7). The box is focusable, so the keyboard can scroll it.
- A side with nothing traded on has an empty tree in the file; the page draws it as a tree of one card.
- A card later in the tree shows its Initial WAR; the first card also shows Full Chain WAR.

### 7. Phone tree (T2)

The first trade's card is drawn in full. An asset row that was traded on is a button with a chevron; opening it draws the next trade's card beneath, indented 16 px with a rule on the left.

- All branches start closed. Opened branches are remembered across redraws, the way opened rows are on Overview.
- A trade reached from two assets opens under the first in asset order. The second shows "Went into the week 1, 2024 trade shown above" (4.14.9.5.3.4).
- Indentation stops growing after the fourth level so cards stay at least 280 px wide at 360 px.

### 8. Picks

One function names an asset everywhere:

| Asset | Name | Second line |
|---|---|---|
| Player | his name | seasons held |
| Pick used by this side | the Player drafted | "2023 1st, pick 1.01" |
| Pick traded before its draft | the Player it became | "2024 3rd, traded before the draft" |
| Pick not yet used | "2027 1st" | "Early 1st (forecast)", its pick value, Still open |

In an All Trades row, where there is no second line, a pick reads "2023 1st (Jahmyr Gibbs)" (4.14.9.3.5).

### 9. Explaining the measures

- The Net Initial WAR and Net Full Chain WAR column headers are buttons marked with a small "?". Hover, focus or tap shows one sentence in a popover; Escape or a tap elsewhere hides it. Each is a button, not a `title` attribute, so it works by touch and keyboard. Making the whole header the button gives a 48 px target on a phone, where the column is 62 px wide.
- `trades-scored.html` is a short static page in the `/next/` shell with four headings: Initial WAR, Full Chain WAR, Won, Lost or Even, and Picks. Its text follows the current site's note (LG-133) and `docs/trades.md`, with its own copy IDs. It links to `../pick-values.html` until next-players builds Pick Values on `/next/`.
- The link sits beside the Trade Results heading and under the trade page's header.

### 10. Former Managers and the two orphan trades

Former Managers are grey with a grey name and appear in the Manager picker after current Managers. In Trade Results every Manager's name is the button that filters All Trades (4.14.9.4.1), so a former Manager's History card opens from Overview's standings, not from this table. The two 2023 trades the site credits to DeekBurg stay as the trades file has them.

### 11. Loading

`trades.json` is fetched when the Trades tab or a trade first opens, then kept. While it loads, the tab shows nothing but the sub-tabs, as the Record Book does. A failed fetch shows the "no trades" line.

### 12. The Trade view is one table (owner, 2026-11-30)

The first build drew a card per asset, some with a strip of season chips and some without, so cards differed in height. The Trade view is now one table: a heading row per side, then one row per asset, all 52 px tall, with one column per season from the trade's season to the current one. A season the asset was not held is an empty outlined cell, and a held season is shaded in three steps of blue or red, like the Season page's week-by-week table. Below 700 px the season cells sit on a second line inside each row, each labelled with its year, and rows are at least 96 px.

- **Alternative considered:** equal-height cards. Rejected: padding short cards to the tallest wastes space, and the seasons would still not line up between assets.

## Risks / Trade-offs

- **[A 324 kB file on a phone]** → It loads only on the Trades tab and is about 35 kB compressed. Sorting 104 trades in the page is instant.
- **[Scenario values move during the season]** → WAR changes weekly. The tests assert counts, names, order and structure from the built files, and read the expected WAR values from the same file instead of fixing them in the test.
- **[A 15-trade tree on a phone]** → T2 starts closed, so the page is one card tall until the visitor opens branches.
- **[Sideways scrolling inside the desktop tree]** → It is the only place on `/next/` that scrolls sideways, and only at 700 px and wider. The current site widens the tree past the page column instead; inside the new shell a scrolling box is simpler and keeps the header in place.
- **[Two definitions of the same measure]** → The old site's note and the new page could drift. The new page's text is checked by `tests/test_site_copy.py` like all copy, and the old note is retired at the cutover.
- **[`docs/trades.md` is registered against `site/trades.js` only]** → The new modules are added to its registration, so later edits keep the doc current.

## Migration Plan

Deploy as any `/next/` change: `python -m ffapp stamp-site` in the Pages workflow. Rolling back means reverting the commit; the Trades tab then links to the current site again. No data moves.

## Open Questions

- Whether the old site's "Most WAR moved" order is missed once the new sorts are in use. It can be added as a fifth sort later without changing the address scheme.
