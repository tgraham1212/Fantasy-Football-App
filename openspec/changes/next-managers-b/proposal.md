# Proposal

## Why

The club page at `/next/managers.html` opens two of its six tabs. Players and Records are greyed out, so a visitor cannot yet see who a Manager has rostered over the years, how the Manager's lineup compares with the league, or how the Manager ranks against the others. The boards for both tabs are agreed (canvas "Site Redesign Directions", page Final: "Manager: Players tab" and "Manager: Records tab (with the report card)"), and the owner settled the open points on 2026-12-08.

## What Changes

- **Players tab opens** (`tab=players`), with three cards:
  - **Best Lineup on Paper:** the league's lineup slots filled with the Manager's highest points-per-game Players, leaving out injured reserve, the taxi squad and Players with fewer than 3 games this season. Each position shows the Manager's points per game above replacement, the league average and a rank among the current Managers, beside a small radar.
  - **WAR by Position:** the Manager's all-time roster WAR at each position, on bars from the centre.
  - **WAR Earned on This Roster:** a row for every Player who has been on the roster, defences and kickers included, with the tier, the WAR of each season, a running total line, weeks on the roster and total WAR. The default order is weeks on the roster, most first. At 700 px and wider it is a scrolling box of about 12 rows with a fixed heading row, a position picker, a name search and headings that sort. Below 700 px it is a list of Player, tier, weeks and total: 15 rows, then "Show all", and a row opens to its seasons.
- **Records tab opens** (`tab=records`), with four parts:
  - **Best At and Weakest At:** the three best-ranked and the three worst-ranked report card measures, ties named.
  - **Against the League (the report card):** nine cards, in both leagues: all-time win rate, best Player found, FAAB overpaid this season, all-play win rate, wins above pace, playoff appearances, trade net (Initial WAR), current ELO and playoff games won. Each shows the value, a rank among the current Managers and a strip with one dot a Manager. A Manager with no value for a measure (no trades, no playoff game) gets the card with words in place of the value, no rank and no dot.
  - **Personal Records:** the eight records with their rank in league history, and under them the league records the Manager holds.
  - **Luck:** the all-play record, wins above pace, opponents' points against the league average and bench points.
- **Former Managers** get the WAR grid, WAR by Position, Personal Records, the league records held and Luck. They get no Best Lineup on Paper and no report card: the report card ranks the current Managers.
- **New calculations in the build**, written to the files the page already reads:
  - the lineup comparison (a Manager's value at each position, the league average and the rank), in the Manager file;
  - the report card (each measure's value, rank, tie mark and the league's values for the strip), in the Manager file;
  - each season's roster WAR rank among that season's Managers, in the roster WAR file.
- The tab row shows Trades and Drafts as the two tabs still to come.

Not in this change: the Trades and Drafts tabs, the four Manager awards and the Players who scored most against a Manager (next-managers-c).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `manager-club-page`: the address state gains `players` and `records`; the tabs to come become Trades and Drafts; the phone layout covers the two new tabs; new requirements for the Players tab, the Records tab and their former Manager and phone forms.
- `manager-history`: new requirements for the lineup comparison and the report card measures in the Manager file.
- `roster-war`: a new requirement for each season's roster WAR rank.

## Impact

- **Code:** `src/ffapp/managers.py` (the lineup comparison and the report card), `src/ffapp/roster_war.py` (the season rank), `src/ffapp/export.py` (order of the files, if the report card reads the trades file); new `site/next/managers-players.js` and `site/next/managers-records.js`; `site/next/managers.js`, `managers-text.js`, `managers.css`.
- **Data:** `site/data/<league>/managers.json` gains `lineup` and `report`; `site/data/<league>/roster-war.json` gains a `rank` in each season's totals. Both are derived files, rebuilt by `python -m ffapp build`.
- **Tests:** `tests/test_managers.py`, `tests/test_roster_war.py`, `tests/layout/test_next_managers.py` (or a second file for the two tabs), `tests/layout/managers_states.py`, `tests/layout/controls.py` (the new controls and views).
- **Documents:** `Calculations.txt` sections 19 and 31, `docs/manager-club-page.md` and its diagram, `docs/roster-war.md` and its diagram, `openspec/glossary.md`, `site-copy.txt`.
- **No new dependency.** The current site's Managers page is unchanged.
