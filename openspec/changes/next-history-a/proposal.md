# Proposal

## Why

History at `/next/` is still a placeholder. The agreed boards make it the league's memory: who won, who has been best over the years, and the records.
- **R8-History (Overview):**
  - the champion cards, plus a dashed card for the season in progress;
  - the all-time standings with gold, silver and bronze finish counts;
  - the league record cards;
  - the Players with the most titles.
- **R8-RecordBook:**
  - eight team categories and six Player categories, each with a gold #1 row, a silver tag for this season's entries and a Top 25 popup;
  - a season filter, a Manager filter and a position filter.
- **R8-States:** the season in progress, a record broken this season or this week, former Managers, ties, the redraft league, the first season of a league, and a filter with no results.

Two items carried from earlier changes land here:
- the Week recap's gold record line links to the Record Book;
- former Managers on Season link to their History record.

The owner decided (2026-11-29):
- **Later tabs:** Overview and Record Book are built now. Trades and Drafts appear as tabs and open the current site's Trades and Draft pages until next-history-b.
- **Best season WAR:** the list shows a Player's full season WAR, named with the Manager who earned the most of it (from `roster-war.json`), plus "and N other(s)" when the season was split.
- **Former Managers:** a card on History Overview, with its own address. Season links to it.
- **Phone:** option H2 (canvas page Phone, board PH-History):
  - champions as one row per season that opens on a tap;
  - the standings fitted to the width;
  - the Record Book showing one category at a time from a picker, with its top 10 and "Show all 25".

A check before proposing: a raw game export (2,028 rows, both leagues) matches the top team records in `records.json`. Two separate codepaths for titles, `records.json` championships and `roster-war.json` titles, agree on every top-25 title holder.

## What Changes

- **History page.** `site/next/history.html` gets the sub-tabs Overview, Record Book, Trades and Drafts.
  - The open tab is kept in the address: `history.html?tab=records`.
  - Trades and Drafts link to the current site (`../#<league>/league/trades` and `../#<league>/league/draft`).
- **Overview** (R8-History):
  - **Champion cards,** newest first: the year, a gold Champion tag, the Manager and Team Name, the record and points, the runner-up, last place (from the toilet bowl in redraft) and the season's best Player with his WAR.
  - **Season in progress:** a dashed card for the current season with the Title Forecast favourite and the next two. It becomes a champion card once the final is played.
  - **All-time standings:** rank, Manager, seasons, record, win %, finish counts (gold, silver and bronze circles), playoff appearances, and points difference as a blue/red bar. Current Managers come first and former Managers sit below a line. Equal records share a rank.
  - **League records:** highest and lowest score, biggest blowout, closest game and best Player game, each linking to its Record Book category.
  - **Players with the most titles:** top 5, one gold dot per title.
- **Former Manager card.** A former Manager's name on any `/next/` page opens `history.html?manager=<id>`. The card shows:
  - their seasons, record, win % and finishes;
  - playoffs, points difference and last places;
  - their best Player and the league records they hold.
- **Record Book** (R8-RecordBook):
  - **Team categories,** top 5 each: highest score, lowest score, biggest blowout, closest game, highest losing score, lowest winning score, highest combined and lowest combined.
  - **Player categories,** with an All, QB, RB, WR, TE and DEF filter (K too in redraft): best game, best season WAR, career WAR, career points, best game on a bench and most titles.
  - **Row marks:** the #1 row is gold, this season's entries carry a silver season tag, and an entry from the latest finished week also carries "New this week".
  - **Top 25:** each list opens its top 25 in a dialog.
  - **Filters:** All seasons or the current season, and a Manager filter. When a Manager has no entry in a category's top 25, the list shows that Manager's own best, greyed, with its rank.
- **States** (R8-States):
  - season in progress;
  - a record broken this season, or this week;
  - former Managers, in grey and listed last;
  - ties;
  - the redraft league;
  - a league in its first season, with lists shorter than five rows instead of padded ones;
  - a filter with no results.
- **Records export additions** (`records.json`):
  - **Best season WAR,** per position: each Player-season's WAR, with the Manager who earned the most of it and how many other Managers shared it;
  - **Career WAR,** per position: WAR summed over every season, with the first and last season;
  - **Manager bests:** each Manager's best entry and rank in every team and Player category, for the filter-with-no-results state.
- **Carried links:**
  - the Week recap's gold record line links to that record's Record Book category;
  - on Season, a former Manager's name links to their History card.
- **Phone (PH-History H2):**
  - champion rows that open on a tap;
  - standings fitted to the width (rank, Manager, record, win %, finishes), with a tap opening the rest;
  - the Record Book as a picker with one category, its top 10 and "Show all 25";
  - nothing scrolls sideways, and touch targets are 48 px.

## Capabilities

### New Capabilities
- `history-page`: the History tab at `/next/`: its sub-tabs, Overview (champions, season in progress, all-time standings, league records, most titles), the former Manager card, the Record Book (team and Player categories, Top 25, filters), its states and the phone layout. New requirement 4.14 and its children.

### Modified Capabilities
- `league-records`: new requirements 4.8.8 and 4.8.8.1 (best season WAR and career WAR lists) and 4.8.9 (each Manager's best entry in every category).
- `week-page`: new requirement 2.12.7.4.1, the record line links to the Record Book.
- `season-page`: requirement 1.6.14 changes. Former Managers still appear in grey, but now link to their History card instead of showing plain text.

### Requirements This Redesign Replaces (recorded, not changed here)
The old site keeps its pages while it is live. On `/next/`, this change departs from the old **League Records tab** (league-records-page 4.9.1 to 4.9.5): its records move to History's Overview and Record Book.

## Impact

- **Backend:** `src/ffapp/league_records.py` gains the WAR lists and Manager bests. It reads the roster split from `src/ffapp/roster_war.py`.
- **New site files:**
  - `site/next/history.js`: load, sub-tabs, address and states;
  - `site/next/history-overview.js`;
  - `site/next/history-records.js`: Record Book, Top 25 dialog and filters;
  - `site/next/history-text.js`: copy;
  - `site/next/history.css`.
- **Changed site files:**
  - `site/next/history.html`: the placeholder is replaced;
  - `site/next/week-recap.js`: the record line links to the Record Book;
  - `site/next/season.js`: former Managers link to their History card.
- **Tests:**
  - `tests/test_league_records.py` (WAR lists, Manager bests);
  - new `tests/layout/history_states.py` and `tests/layout/test_next_history.py`;
  - History views and controls in `tests/layout/controls.py`;
  - the Week and Season tests for the two links;
  - copy IDs NX-388 and on.
- **Docs:**
  - `docs/next-site.md`: a History section, with its diagram redrawn;
  - `docs/league-records.md`: the new lists, with its diagram redrawn;
  - `Calculations.txt` section 23: the WAR lists and Manager bests.
- **Unchanged:** the old site, the refresh schedule and the stored data.
- **Context budget:**
  - files read: about 50k tokens (`league_records.py`, `season.js` and `season-tables.js` as the page pattern, `week-recap.js`, `shell.js`, `season_states.py`, `controls.py` around the next views, the R8 boards);
  - files written: about 50k.
