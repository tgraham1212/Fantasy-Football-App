# Design

## Context

See `proposal.md` for the motivation. The endpoint is board R16-ManagerTabs on the canvas (page Round 12), drawn on 2026-12-11 from both leagues' built files by `gen_r16_tabs.py` (session scratchpad). The club page (`site/next/managers.js` and its modules) draws a tab from files the build writes and does no arithmetic of its own.

Checked against the built files of 2026-12-08:

| Piece on the board | Where it comes from today |
|---|---|
| Trades, record, net Initial WAR, net Full Chain WAR | `trades.json` (`rankings[]`: `trades`, `won`, `lost`, `even`, `net_initial`, `net_chain`) |
| Each trade: what was got and given, Initial, Full Chain, margin, result, tree size | `trades.json` (`trades[]` and `nodes[<tx>:<user>]`: `assets`, `initial`, `chain`, `margin`, `result`, `tree_size`) |
| Picks, hits, busts, steals, reaches, total WAR against slot, over all drafts | `draft.json` (`all_drafts[]`) |
| A Manager's figures for one draft | `draft.json` (`seasons[season].summary`) |
| Each pick: Player, WAR, slot WAR, WAR against slot, marks, keeper | `draft.json` (`seasons[season].picks[]`) |
| Whether a class is still being graded | `draft.json` (`seasons[season].window_complete`, `status`) |
| A Player's starts against each Manager | each Player file's `against` list (`players/p/<id>.json`) |

Not built anywhere: a rank on the trade rankings and the all-drafts summary; a Manager's trade partners; the Players who scored most against a Manager (the Player files hold it from the Player's side only, across about 1,000 files a league).

Measured for the board:

| | Dynasty | Redraft |
|---|---|---|
| Managers with a club page | 16 (4 former) | 12 |
| Trades a Manager | 0 to 35 | 0 to 8 |
| Managers with no trade | 1 (former) | 3 |
| Full Chain WAR | yes | none |
| Picks a Manager | 3 to 24 | 83 to 85 |

## Goals / Non-Goals

**Goals:**

- Building the change produces board R16, section for section.
- Every number on the two tabs and the new card is written by the build and tested there; the page formats, filters, sorts and draws.
- The new views pass the club page's text fit and accessibility checks at every standard width, with the longest stored names.

**Non-Goals:**

- The four Manager awards (Pickup, Steal, Bust and Trade of the Year).
- A trade tree on the club page; History's trade page keeps it.
- Changing how a trade, a pick or a start against a Manager is valued.
- The current site, and History's Trades and Drafts tabs.

## Decisions

### 1. Ranks and trade partners are written by the build

`trades.json` gains, on each `rankings[]` row, `rank_initial`, `rank_chain` (dynasty only), `rank_trades` and `of`, and for each Manager a `partners` list:

```
rankings[]: { uid, trades, won, lost, even, net_initial, net_chain, rank_initial, rank_chain, rank_trades, of }
partners[uid]: [ { uid, trades, won, lost, even, net } ]
```

`draft.json` gains `rank` and `of` on each `all_drafts[]` row. Ranks use the report card's rule (1 plus the number strictly better; ties share), from `manager_report.rank_among`.

*Why not in the page:* the page's rule is that it draws what the build writes; a rank or a sum worked out in JavaScript has no unit test and no entry in `Calculations.txt`. *Alternative considered:* a new file for the club page. Rejected: the two tabs already need `trades.json` and `draft.json` for the rows.

### 2. The page filters and sorts, and picks the three best and worst

Choosing a Manager's nodes from `trades.json`, their picks from `draft.json`, and the three highest and lowest margins or WAR against slot is selection and ordering, not arithmetic, as the roster WAR grid sorts and filters today. The list of trades is drawn from `trades[]` and `nodes`, as History's All Trades list does, through the same row helpers where they fit (`history-trades.js`), so a pick in a trade reads the same in both places.

### 3. The Players against a Manager are turned around in the build

`player_journey.league_against` already gathers every start against every Manager for the Player files. The Manager file gains `against`: the ten rows of 4.5.16 for each Manager, built from the same record, so the two sides cannot disagree (scenario "Agreement with the Player file").

```
against: [ { player_id, name, position, starts, points, usual, won, lost, top: { points, week, season } } ]
```

Points per game is `points / starts`, formatted by the page as on the Player profile. `export.py` builds the Player records before `managers.json` is written; if the order is the other way today, `managers.json` moves after it, as it moved after the trades file in next-managers-b. *Alternative considered:* the page reading every Player file. Rejected: about 1,000 requests for one card.

### 4. A trade row opens History; the club page draws no tree

Each row of Every Trade is a link to `history.html?league=<league>&tab=trades&trade=<id>` (4.14.9.5). The tree size is shown as "3 trades" so a visitor knows what is behind the link. *Alternative considered:* the tree inside the club page. Rejected by the owner's go-ahead on recommendation 3: it would be a second copy of a page that works.

### 5. The result mark carries the margin

Reviewing the board, a row can read "Lost" beside an Initial WAR of -0.06, because the result compares the two sides. The mark's hover and spoken text give the margin ("Lost by 0.61 WAR"); no column is added (the owner's captions rule: headings first, then hover). Best Trades and Worst Trades show the margin as their figure.

### 6. Every Pick is one table in the roster WAR grid's box

The table reuses the grid's scrolling box, fixed heading, pickers and sorting headings from `managers-players.js`, and on a phone its list with "Show all". The Season picker opens on all drafts for 30 picks or fewer and on the latest draft above that, so a dynasty Manager sees everything at once and a redraft Manager sees one 14-pick draft.

### 7. "Still moving" comes from the draft file

A class is marked when `window_complete` is false or the season's status is in progress. Three of five dynasty classes and the current redraft class carry it today.

### 8. Loading and state

`trades.json` is loaded for the Trades tab and `draft.json` for the Drafts tab, on first opening, as `records.json` is for Records. The pickers' and sorts' state is kept while the visitor stays on the Manager and is not in the address, as with the roster WAR grid. `body[data-managers-ready]` gains `-trades` and `-drafts`.

### 9. New modules

`site/next/managers-trades.js` and `site/next/managers-drafts.js`; the Scored Most Against card goes in `managers-h2h.js`. Every new import carries `?v=__BUILD__`. Text goes in `managers-text.js` under new copy IDs. Colours come from the existing tokens (`--better-*`, `--worse-*`, `--heat-*`, `--neutral`, the position pills); no new colour.

## Risks / Trade-offs

- **The whole layout check grows.** Two tabs in two leagues and three browsers add views to the text fit test, the slowest in the suite (shard 1 ran 16.0 of 20 minutes after next-managers-b). → Rewrite `tests/layout/weights.json` from the whole run, as last time, and record each shard's time.
- **A draft file is large** (redraft: 84 picks for each of 12 Managers over six seasons). → It is loaded only when the Drafts tab opens, and History already loads the same file.
- **Six tabs at 360 px.** The tab row already holds six tabs (two greyed); they only become links. → Covered by the existing phone and touch target checks.
- **"Against Usual" colour.** Red means the Player beat his usual game, which hurt the Manager; on the Player profile the same figure is blue when he beat it. → The help tip on the heading says which way it reads; the figure keeps its sign.
- **Shared row helpers with History.** A change to one page's row could move the other. → The helpers are imported, not copied, and both pages' tests run in the whole check.

## Migration Plan

No stored data changes. `python -m ffapp build` rewrites the three derived files with the new entries; an older page ignores them. `tests/layout/test_next_managers.py::test_tabs_to_come` is renamed `test_six_open_tabs`. Rollback is a revert of the commit.

## Open Questions

Assumptions made from the board and its review, for the owner to confirm or change:

- **A.** The result mark carries the margin as hover and spoken text (decision 5); no margin column.
- **B.** A current redraft class is marked "Still moving" like an open dynasty class.
- **C.** Trade Partners lists every partner (the board shows eight and "2 more below" only to save room).
- **D.** On a phone, Every Trade starts with 10 rows and Every Pick with 15, then "Show all".
- **E.** A former Manager's Head to Head tab also gets the Scored Most Against card.
- **F.** The four Manager awards are a later change, not part of the Managers tab's completion.
