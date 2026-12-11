# Proposal

## Why

The club page at `/next/managers.html` opens four of its six tabs. Trades and Drafts are greyed out, so a visitor who wants one Manager's trades or picks has to go to History and filter. The owner asked for a wireframe from the explore recommendations and then for this proposal "using the artifact as an endpoint": canvas "Site Redesign Directions", page Round 12, board "Managers: the Trades and Drafts tabs" (R16-ManagerTabs, 2026-12-11). This change builds that board.

## What Changes

- **Trades tab opens** (`tab=trades`), as board section 1:
  - **Four tiles:** trades (with the place by count), won, lost and even, net Initial WAR and net Full Chain WAR, the last two with a rank among the Managers who have traded.
  - **Trade Partners:** a row for each Manager traded with: trades, record and the net WAR against them on a bar from the centre.
  - **Best Trades and Worst Trades:** the three trades furthest ahead of the other side and the three furthest behind.
  - **Every Trade:** newest first, with what was got and given, Initial and Full Chain WAR, the result and the size of the trade's tree, and pickers for season and trade partner. A row opens that trade on History, where the tree already is; the club page draws no tree.
- **Drafts tab opens** (`tab=drafts`), as board sections 2 and 3:
  - **Six tiles:** picks, WAR against slot with a rank among the Managers who have drafted, hits, busts, steals and reaches.
  - **Class by Class:** a cell for each of the league's drafts with the Manager's WAR against slot, picks and best pick; a class still being graded is marked "Still moving".
  - **Best Picks and Worst Picks:** three each.
  - **Every Pick:** one table with season and position pickers and headings that sort, in a scrolling box with a fixed heading. It opens on every draft for a Manager with 30 picks or fewer and on the latest draft for a Manager with more (a redraft Manager has 83 to 85).
- **Scored Most Against**, a new card on the Head to Head tab (board section 4): the ten Players with the most points in starts against this Manager.
- **The states on board section 5:** a Manager with no trades keeps the tab and reads one line; a former Manager gets both tabs in grey with their own figures; redraft shows no Full Chain figure.
- **Phone layouts** (board section 6): tiles two across, a trade or a pick as a stacked row, the class strip swiped sideways, long lists starting short with "Show all".
- **New figures in the build**, so the page draws and does no arithmetic:
  - in the trades file, each Manager's ranks (net Initial WAR, net Full Chain WAR, number of trades) and their trade partners;
  - in the draft file, each Manager's rank by total WAR against slot over all drafts;
  - in the Manager file, the ten Players who scored most against each Manager.
- **The tab row** has six open tabs; no tab is greyed out.

Not in this change: the four Manager awards (Pickup, Steal, Bust and Trade of the Year), which need four definitions of their own and belong on the Players hub and History as well (a later change); a trade tree on the club page; any change to how a trade or a pick is valued.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `manager-club-page`: the address state gains `trades` and `drafts`; "Tabs to come" becomes a requirement for six open tabs; the phone layout covers the two new tabs; new requirements for the Trades tab, the Drafts tab, the Scored Most Against card and their no-trades, former Manager and phone forms.
- `manager-history`: new requirements for the Players who scored most against a Manager, in the Manager file.
- `league-trades`: new requirements for each Manager's trade ranks and trade partners, in the trades file.
- `league-draft`: a new requirement for each Manager's rank over all drafts, in the draft file.

## Impact

- **Code:** `src/ffapp/trades.py` (ranks, partners), `src/ffapp/draft.py` (rank), `src/ffapp/managers.py` or `manager_report.py` with `player_journey.py` (the against list), `src/ffapp/export.py` (order, if the against list needs the Player records first); new `site/next/managers-trades.js` and `site/next/managers-drafts.js`; `site/next/managers.js`, `managers-h2h.js`, `managers-text.js`, `managers.css`, `managers.html`.
- **Data:** `site/data/<league>/trades.json` gains ranks in `rankings` and a `partners` list for each Manager; `draft.json` gains a rank in `all_drafts`; `managers.json` gains `against`. All are derived files, rebuilt by `python -m ffapp build`.
- **Tests:** `tests/test_trades.py`, `tests/test_draft.py`, `tests/test_managers.py`; a new `tests/layout/test_next_manager_trades.py`; `tests/layout/test_next_managers.py` (address, tab row, phone, text fit), `tests/layout/managers_states.py`, `tests/layout/controls.py`.
- **Documents:** `Calculations.txt` sections 19, 25 and 28; `docs/manager-club-page.md`, `docs/trades.md`, `docs/draft.md` and their diagrams; `openspec/glossary.md`; `site-copy.txt`.
- **No new dependency.** The current site and the History tabs are unchanged.
