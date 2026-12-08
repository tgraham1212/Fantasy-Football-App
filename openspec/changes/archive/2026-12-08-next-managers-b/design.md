# Design

## Context

See `proposal.md` for the motivation. The club page (`site/next/managers.js` and its modules) draws a tab from files the build writes; the page does no arithmetic beyond a position rank. Checked against the built files of 2026-12-08:

| Piece on the boards | Where it comes from today |
|---|---|
| WAR grid: Players, season WAR, weeks, total, tier | `roster-war.json` (`managers[id].players`: `seasons[season].war` and `.weeks`, `war`, `tier`) |
| WAR by Position | `roster-war.json` (`managers[id].totals.all.by_position`) |
| Eight personal records and their rank in league history | `managers.json` (`records`) |
| Luck: all-play, wins above pace, opponents' points, bench points | `managers.json` (`history.luck`) |
| League records held | `records.json` (first place on a list), as the old History card read it |
| Report card inputs | `managers.json` (`all_time`, `players.best`, `faab`, `history`, `rating`, `playoff_record`) and `trades.json` (`rankings[].net_initial`) |
| Lineup inputs | `positions/<season>.json` (each team's Players with points per game, games, reserve and taxi marks; replacement level by position) |

Not built anywhere: the lineup comparison, the report card's ranks, and a season's roster WAR rank.

A spreadsheet of the nine measures for all 24 current Managers was made during the proposal (session scratchpad, `report-card-measures.csv`). It shows:

- every measure separates the Managers (10 to 12 distinct values of 12), except playoff appearances (4 or 5 distinct), where ties are the norm;
- three redraft Managers have no trade and two dynasty Managers have no playoff game, so "no value" is a real state in both leagues;
- a Manager has had 57 to 167 Players in dynasty (median 98) and 129 to 190 in redraft (median 166).

## Goals / Non-Goals

**Goals:**

- Every number on the two tabs is written by the build and tested there; the page formats and draws.
- The WAR grid stays usable at 190 rows: one scroll box, a fixed heading, sort, position filter and search, with no new kind of control.
- The two tabs pass the club page's existing text fit and accessibility checks at every standard width.

**Non-Goals:**

- The Trades and Drafts tabs, the Manager awards and the Players who scored most against a Manager (next-managers-c).
- A report card for former Managers, or a second ranking over everyone who ever managed (owner, answer 4).
- Changing how any of the nine underlying figures is worked out.
- The current site's Managers page.

## Decisions

### 1. The lineup comparison and the report card are worked out in the build

`src/ffapp/managers.py` gains two pure functions and the Manager file two entries.

```
lineup: { season, positions: [ { pos, players: [{player_id, name, ppg}], value, average, rank, of } ] }
report: [ { key, value, shown, rank, of, tied, values: [ {user_id, value} ] } ]
```

`values` holds the league's values for the strip, so the page does not have to read twelve Managers to draw one card.

*Why not in the page:* the page's rule is that it draws what the build writes; a rank worked out in JavaScript has no unit test and no entry in `Calculations.txt`. *Alternative considered:* a new `report.json`. Rejected: one more file to load for one tab, and the Manager file is already read.

### 2. The report card is added after the trades file is built

`export.py` writes `managers.json` before it builds `trades.json`, and the trade net comes from the trades file. The report card is therefore set by a function that takes the Manager file's body and the trades rankings and runs after the trades export, and `managers.json` is written after it, as `roster-war.json` is written after the awards for its tiers. *Alternative considered:* moving the trades export earlier. Rejected: a wider reorder for one number.

### 3. The nine measures

| Key | Value | Shown as | Best is | No value when |
|---|---|---|---|---|
| `win_rate` | all-time win rate | 57% | highest | |
| `best_player` | WAR of the best Player (4.5.9) | 7.55 WAR | highest | no Player on record |
| `faab_overpaid` | FAAB overpaid this season | $24 | lowest | |
| `all_play` | all-play wins / all-play games | 61% | highest | |
| `wins_above_pace` | wins above pace | −1.9 | highest | |
| `playoffs` | playoff seasons / finished seasons | 3 of 4 | highest | no finished season |
| `trade_net` | trade net, Initial WAR | +8.4 | highest | no trade |
| `elo` | displayed rating | 1338 | highest | no rating |
| `playoff_wins` | playoff win rate | 4–2 | highest | no playoff game |

- **Playoff appearances rank by share, not count.** The board ranks "3 of 4" by the count. A Manager who joined in 2024 has fewer seasons to count, so the share is the fair comparison; the card still reads "2 of 2". **Assumption A, for the owner to confirm.**
- **Rank and ties:** rank = 1 + the number of Managers with a strictly better value; equal values share a rank and are marked tied; `of` is the number of Managers with a value.
- **Best At and Weakest At** are worked out on the page from the ranks: the three lowest and the three highest rank numbers, every measure equal to the third included. With fewer than six ranked measures a measure can appear in both lists; in that case Weakest At leaves out any measure already under Best At.

### 4. Best Lineup on Paper (owner, answer 5, option Z)

- **Slots:** the league's starting slots from `starter_slots(league)`, which the positions build already uses.
- **Eligible:** on the roster, not on injured reserve, not on the taxi squad, 3 or more games this season (`positions/<season>.json`: `reserve`, `taxi`, `games`).
- **Fill:** fixed positions first, each by points per game, highest first; then each flex slot by the highest points per game above replacement among the Players left who may fill it. A position with two slots sums its two Players. FLEX is its own row, as on the board.
- **Value:** sum of (points per game − the position's replacement level), to 2 decimals. A slot nobody can fill adds nothing; a position with no Player has no value and takes no rank.
- **Average and rank:** over the current Managers with a value at that position.
- The radar is drawn from the same six values, scaled between the league's lowest and highest at each position, with the league average as a dashed outline. The card's table is the accessible form of the radar; the radar carries a label that names it and is hidden from the row-by-row reading.

### 5. The season roster rank goes in the roster WAR file

`roster_war.py` already writes `managers[id].totals[season].war`. It adds `rank` beside it: the Manager's place by that season's WAR among the Managers with a total for that season. The grid's season heading reads it ("Roster 7th").

### 6. The WAR grid

- **One table at 700 px and wider**, inside a box with a fixed height of 12 rows (40 px each) under a sticky heading row. The box takes keyboard focus (`tabindex="0"`, a group label), as the Keeper Eligible table on History does, so it scrolls with the arrow keys.
- **Columns:** position pill and name (a link to the Player profile), tier chip, one cell a season, the running total line, Weeks, Total.
  - A season cell is shaded from blue to red by its WAR, full at 3 wins, with the number on it; an empty dashed cell for a season off the roster.
  - The running total line is a small SVG, one point a season on the roster.
  - Weeks is the sum of `seasons[season].weeks`.
- **Controls:** the Player standings' (`players-standings.js`): a position picker and a name search above the table, and headings that sort. Their state is not kept in the address: it is a view of one card, and the address already holds league, Manager and tab.
- **Default order:** weeks, most first; ties by total WAR, then name.
- **Sorting by a season** puts Players off the roster that season last, in either direction.
- **Below 700 px:** rows of Player, tier, weeks and total, each a `details` element whose summary is the row (48 px), opening to the season cells; the first 15, then "Show all" (the shared `showMoreHtml`). No inner scroll box.
- **190 rows** are drawn once and filtered by hiding rows; a redraw on every keystroke would rebuild 190 small charts.

### 7. The Records tab

- **Report card cards** are not links. The board drew them as links, but most measures have no page of their own yet; links can be added when next-managers-c builds the trade and draft views.
- **Rank chip colours** follow the board: ranks 1 to 3 strong blue, 4 and 5 blue, 6 and 7 neutral, 8 and 9 red, 10 and below strong red, scaled to the number ranked when fewer than 12. The tokens are the existing better, worse and neutral ones; any new pair goes into `tests/test_colour_contrast.py`.
- **The strip:** twelve dots on a line from worst (left) to best (right); the Manager's dot larger and in the Manager's colour. It is one picture with a label stating the value and rank; the rank chip gives the same fact in text.
- **Personal Records:** eight cards. A card links to the week it happened in when that week is in the shown season's files, as the This Season cards do.
- **League records held:** every list in `records.json` where the Manager's entry has rank 1.
- **Luck:** four figures and one help tip on the heading (`helpHtml`), per the owner's captions rule.

### 8. Former Managers

Players: WAR by Position and the grid. Records: Personal Records, League records held, Luck. `lineup` and `report` are written for current Managers only, so the page draws those parts only when they exist.

### 9. Files

- New: `site/next/managers-players.js`, `site/next/managers-records.js`, `tests/layout/test_next_manager_tabs.py`.
- Changed: `site/next/managers.js` (the tab list and the file loads: the Records tab also needs `records.json` for a current Manager), `managers-text.js` (copy IDs from NX-1366), `managers.css`, `managers.html` (two containers), `tests/layout/managers_states.py` (the longest values for the new fields), `tests/layout/controls.py`.

### 10. Feature documents

- `docs/manager-club-page.md` and `tools/manager_club_page_diagram.py`: the two tabs, the lineup comparison and the report card.
- `docs/roster-war.md` and `tools/roster_war_diagram.py`: the season rank. The three diagrams that share its drawing code (`player_awards`, `player_profile`, `players_hub`) are redrawn if the shared text changes.
- `Calculations.txt`: section 19 (the lineup comparison and the report card) and section 31 (the season rank).

## Risks / Trade-offs

- [A grid of 190 rows with a chart in each is slow to draw on a phone] → the phone list draws 15 rows until "Show all"; the season cells of a row are drawn when it opens.
- [A scroll box inside a page can trap a wheel or a keyboard user] → the box has a fixed height, takes focus and has a label; the accessibility check runs on the tab; the phone has no inner box.
- [Nine cards on a phone make a long Records tab] → one column as agreed; Best At and Weakest At lead, so the summary is on the first screen.
- [Ranking the playoff measure by share differs from the board] → stated as Assumption A; a one-line change either way.
- [The layout check's shard 7 ran 18.8 of 20 minutes after next-managers-a] → the tasks rewrite `tests/layout/weights.json` from this change's full run.
- [The requirements check reports the named tests as missing until they are written] → the first task of each group writes its tests; the change is not committed before they exist.

## Open Questions

None that change the specs or tasks. Assumption A is recorded above for the owner's review of the proposal.
