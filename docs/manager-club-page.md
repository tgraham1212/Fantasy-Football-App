# How the Managers Tab Works

The Managers tab at `/next/managers.html` has two views. Without a Manager in the address it is **the wall**: a card for each current Manager in standings order, and former Managers below in grey. With `manager=<Sleeper user id>` it is that Manager's **club page**: a top bar in the Manager's colour and six tabs: Overview, Head to Head, Players, Records, Trades and Drafts. Players and Records came with next-managers-b; Trades, Drafts and the Scored Most Against card with next-managers-c.

There are 28 club pages: 12 current and 4 former Managers in dynasty, and 12 current Managers in redraft.

The build works out every number ahead of time. The page calculates only three things: a Player's rank at his position within the Players hub file, the head-to-head titles, and which report card measures rank best and worst. On the Trades and Drafts tabs it only picks, filters, sorts and counts rows the build has already scored. The formulas are in `Calculations.txt`. "Calc N" in the diagram means section N of that file.

A Manager's name on any `/next/` page opens the club page.

- **Code:**
  - `site/next/managers.html` and `site/next/managers.js`: the page, its address state, loading, the top bar, the tabs and the picker;
  - `site/next/managers-wall.js`: the wall;
  - `site/next/managers-overview.js`: the Overview tab's cards;
  - `site/next/managers-h2h.js`: the Head to Head tab, with the Scored Most Against card;
  - `site/next/managers-players.js`: the Players tab (the lineup card, WAR by Position and the WAR grid with its filters and sorting);
  - `site/next/managers-records.js`: the Records tab (the report card, Personal Records, the league records held and Luck);
  - `site/next/managers-trades.js`: the Trades tab (the tiles, Trade Partners, Best and Worst Trades and Every Trade);
  - `site/next/managers-drafts.js`: the Drafts tab (the tiles, Class by Class, Every Pick and Best and Worst Picks);
  - `site/next/managers-text.js`: every word on the page, each with a copy ID;
  - `site/next/managers.css`: the layout and its fit rules;
  - `site/next/medals.js`: the Champion and Toilet Bowl medals;
  - `site/next/names.js`: turns every Manager name on `/next/` into a link to the club page;
  - `src/ffapp/managers.py`: the Manager file, with the rival rule;
  - `src/ffapp/manager_report.py`: the lineup comparison, the report card and Scored Most Against;
  - `src/ffapp/trades.py` and `src/ffapp/draft.py`: each Manager's trade ranks and trade partners, and the rank over all drafts (`docs/trades.md`, `docs/draft.md`);
  - `tools/report_card_analysis.py`: the lineup comparison and the report card recalculated from the built files, with a spreadsheet for checking;
  - `tools/manager_tabs_analysis.py`: the trade ranks, trade partners, draft ranks and Scored Most Against recounted from the built files and compared with the build (`--csv` writes spreadsheets);
  - `src/ffapp/roster_war.py`: the club tiers (`docs/roster-war.md`).
- **Runs:** nothing of its own. `python -m ffapp build`, and the export at the end of every cold run, write the files the page reads.
- **Tests:** `tests/layout/test_next_managers.py` covers both views, every card and the text fit, using the states in `tests/layout/managers_states.py`; `tests/layout/test_next_manager_tabs.py` covers the Players and Records tabs; `tests/layout/test_next_manager_trades.py` covers the Trades and Drafts tabs and Scored Most Against; `tests/layout/test_next_manager_links.py` covers the name links on every page; `tests/test_managers.py` covers the rival rule, Scored Most Against, and checks the head-to-head records against each other; `tests/test_trades.py` and `tests/test_draft.py` cover the ranks and the trade partners; `tests/test_roster_war.py` covers the club tiers.

## Diagram

![How the Managers tab is made: sources, storage, calculations, the files the page reads and what the wall and the club page show](images/manager-club-page/diagram.svg)

Read it left to right:
- a solid box is a record, committed to git and kept forever;
- a dashed box is rebuilt and never committed;
- column 5 is what a visitor sees.

After changing a source, a stored path, a calculation or what the page reads, redraw the diagram with `python -X utf8 tools/manager_club_page_diagram.py`. Its wording must match this document.

## 1. Where the Data Comes From

| Source | What it gives the page | Limit |
|---|---|---|
| Sleeper league data | Rosters with lineup slots, every game's score, the brackets, team logos and avatars | Logos and avatars load from Sleeper's image server in the visitor's browser; initials show when one is missing |
| The Manager directory (`config/leagues.yaml`) | The first name the page shows and one colour for each person | A former Manager is always grey |
| The season Forecast (Calc 7, 9, 10) | The Playoff Forecast now and after each week, and the win probability of the next game | The value now can be newer than the last weekly value while a week's games are in progress |
| Player WAR (Calc 16) | Each Player's season WAR | Regular-season weeks only |

## 2. Where It Is Stored

The page reads eight files, all derived data that the build rewrites and git does not hold:

| File | Used for | Loaded |
|---|---|---|
| `site/data/<league>.json` (the league file) | Place, record and Playoff Forecast on the wall and in This Season; the Forecast after each week | Both views |
| `site/data/<league>/managers.json` (the Manager file) | Everything else on the wall and the top bar; the roster; This Season's last result and next game; Every Season; Head to Head; Scored Most Against | Both views |
| `site/data/<league>/roster-war.json` | Club Legends; on the Players tab, WAR by Position and the WAR grid | A club page |
| `site/data/<league>/players/<season>.json` (the Players hub file) | The roster's season WAR and position rank | A current Manager's club page |
| `site/data/<league>/schedule.json` | The next meeting with the rival | A current Manager's club page |
| `site/data/<league>/records.json` | A former Manager's points difference and last places; the league records a Manager holds | A former Manager's club page; anyone's Records tab |
| `site/data/<league>/trades.json` (the trades file) | Every trade with each side's Initial WAR, Full Chain WAR and result; each Manager's totals and ranks; the trade partners | The Trades tab |
| `site/data/<league>/draft.json` (the draft file) | Every pick with its WAR, the WAR expected at its slot and its marks; each draft's totals; the totals and rank over all drafts | The Drafts tab |

The records behind them are the league data in `data/leagues/`, the Forecast records in `data/odds/` and the WAR files in `data/war/`.

## 3. How It Is Calculated

1. **Manager history (Calc 19).** The build works out each Manager's all-time record, final places, playoff seasons, last five results and the record against every other Manager.
2. **The rival (Calc 19).** The rival is the Manager set in the league configuration (redraft), or else the nemesis: the opponent with the lowest win rate over at least 5 games, ties broken by the larger points deficit. It was 4 games until 2026-12-08.
3. **ELO (Calc 15).** One rating a Manager, updated after every game.
4. **Club tiers (Calc 31).** Legend, Icon and Favorite are counted by seasons. The file also marks a pair one elite season from a higher tier; the page does not show it (owner, 2026-12-08). The rules are in `docs/roster-war.md`.
5. **The lineup comparison (Calc 19).** For each current Manager the build fills the league's lineup slots with the roster's highest points-per-game Players, leaving out injured reserve, the taxi squad and anyone with fewer than 3 games this season. A position's value is the sum of its starters' points per game above the replacement level; beside it go the league average and the Manager's rank. It is empty until Week 3 has been played.
6. **The report card (Calc 19).** Nine measures the build has already worked out, each ranked among the current Managers who have a value: all-time win rate, the best Player's WAR, FAAB overpaid this season (less is better), all-play win rate, wins above pace, the share of finished seasons in the playoffs, trade net in Initial WAR, ELO, and playoff win rate. Equal values share a rank and are marked tied. A Manager with no trade, no playoff game, no finished season or no rating has no value for that measure and is left out of its ranking. The Manager file is written after the trades file for this reason.
7. **Season roster rank (Calc 31).** Each season's place by total roster WAR among that season's Managers.
8. **On the page:**
   - **Position rank:** a Player's rank at his position by season WAR among the Players in the hub file.
   - **WAR bar:** from the centre, right for a positive WAR and left for a negative one, full at 1.5 wins.
   - **Every Season point:** height on the chart = (place − 1) / (teams − 1), with 1st at the top.
   - **Overview columns:** from 1160 px the page has two columns. A roster of 18 or more Players (dynasty) has Club Legends beside it; a shorter one (redraft) has Club Legends across the page below. Measured on all 24 current Managers, the columns end within 228 px of each other.
   - **Head-to-head titles:** win rate = (wins + half the ties) / games. The favourite opponent has the highest and the toughest the lowest, among opponents met 5 or more times, ties broken by points difference. Most played is the most games, with every tied opponent named. One qualifying opponent is the favourite at a win rate of .500 or better and the toughest otherwise.
   - **Small sample:** a pairing with fewer than 5 games is muted and marked, and cannot take a title.
   - **Next meeting:** the first week still to play in which the two meet.
   - **Best At and Weakest At:** up to three best-ranked report card measures from the upper half of the Managers ranked, and up to three worst-ranked from the lower half, with every measure tied on the third, so a Manager ranked 2nd at something is never called weakest at it; a rank is compared as its place among the Managers ranked, so a measure ranked over 9 Managers sits fairly beside one ranked over 12.
   - **A dot on a strip:** its place between the league's lowest and highest value, with the best at the right.
   - **The WAR grid:** weeks on the roster is the sum of a Player's weeks in each season; the default order is weeks, most first, then total WAR.
   - **Best and Worst Trades, Best and Worst Picks:** the three highest and three lowest by the margin (trades, among won and lost trades) or by WAR against the slot (picks) that the build wrote.
   - **Every Pick's opening draft:** all drafts for a Manager with 30 picks or fewer, else the latest draft.
9. **Trade ranks and partners (Calc 28).** Each Manager's count of trades, net Initial WAR and net Full Chain WAR (dynasty) are ranked among the Managers with a trade. A partner row counts the trades with one other Manager, the record over them and the sum of the Manager's margins; a three-sided trade counts once under each other Manager.
10. **Rank over all drafts (Calc 25).** Total WAR against the slot over every graded pick, ranked among the Managers with one.
11. **Scored Most Against (Calc 19).** The ten Players who scored the most starting against the Manager in the Meaningful Games: starts, points, points per game against the Player's usual, the Manager's record in those games and the highest game. It turns around the "against" rows of the Player files, so the Manager file is written after them.

The build tests check the head-to-head records against each other: every pair's record equals its opposite with wins and losses swapped and points for and against swapped, and over a league wins equal losses.

## 4. What It Shows

| View | What a visitor sees |
|---|---|
| The wall | A card for each current Manager, in standings order: colour, place, name, Team Name, last five results, record, Playoff Forecast, ELO and all-time record. Former Managers follow under their own heading, in grey, with their seasons and record. Below 700 px the wall is a list with place, colour, name, last five results, record and Playoff Forecast |
| Top bar | A band in the Manager's colour, the logo, the name, the Team Name and first season, a Champion medal for each title and a Toilet Bowl medal for each toilet bowl, then the all-time record, playoff appearances, ELO and rival |
| Tabs and picker | Six tabs: Overview, Head to Head, Players, Records, Trades and Drafts. The picker lists every Manager, current first, and keeps the open tab. "All Managers" returns to the wall |
| Overview: Roster | The whole roster in the groups starters, bench, injured reserve and taxi squad. A starting slot is drawn in its position's colour and FLEX in the three it can hold; an injured reserve slot is tinted red and a taxi slot gold; a bench slot is plain. Each Player has his NFL team, injury status, position rank, season WAR on a bar and points per game. In the redraft league a keeper-eligible Player has a gold KE badge after his name (the words under his name on a phone) |
| Overview: This Season | Record, place, points for and ELO; the Playoff Forecast now and a line with one point for each forecast week; the last result and the next game with its win Forecast, each a link to that week |
| Overview: Every Season | A line of final places, 1st at the top, with a point a season: blue for a playoff season, grey for a missed one, a dashed ring for the season in progress, and the Champion or Toilet Bowl medal for a season that won one |
| Overview: Club Legends | Legends, Icons and Favorites with club WAR and seasons; "None yet" for an empty tier |
| Players: Best Lineup on Paper | A row a position with the Players chosen, the Manager's points per game above replacement, the league average and the rank, beside a small radar with a spoke a position. On a phone each row is two lines |
| Players: WAR by Position | All-time roster WAR at each position on a bar from the centre |
| Players: WAR Earned on This Roster | Every Player who has been on the roster, defences and kickers included: tier, each season's WAR on a blue-to-red cell, a running total line (1000 px and wider), weeks and total, with each season's roster rank under its heading. At 700 px and wider it is a box of 12 rows that scrolls on its own under a fixed heading row; the headings sort, and a position picker and a name search limit the rows. Below 700 px it is a list of Player, tier, weeks and total: 15 rows, then "Show all"; a row opens to its seasons. The filters and the order are not kept in the address |
| Records: Best At and Weakest At | Up to three best-ranked measures from the upper half of the league and up to three worst-ranked from the lower half; a line says so when a half is empty |
| Records: Against the League | Nine cards, in both leagues: the value, the rank on a chip from blue to red, and a strip with a dot a Manager; pointing at or tapping a dot names its Manager under the strip. A measure with no value reads why ("No trades") with no rank and no dot for this Manager |
| Records: Personal Records | Eight records with where each happened and its rank in league history; a record from this season links to its week. Under them, the league records the Manager holds |
| Records: Luck | The all-play record, wins above pace, opponents' points against the league average and bench points, explained in the heading's help tip |
| Players and Records, former Manager | The WAR grid and WAR by Position; Personal Records, the league records held and Luck. No Best Lineup on Paper and no report card, which ranks the current Managers |
| Overview, former Manager | A summary in place of Roster and This Season: seasons, record, win percentage, final places, playoff appearances, points difference, last places and best Player |
| Head to Head | The rival with the record and the next meeting; the favourite, toughest and most played opponents; a row for every Manager ever met, ordered by points difference, with record, playoff record, the difference on a bar and the last meeting. Below 700 px a row opens to the playoff record and the last meeting |
| Head to Head: Scored Most Against | Up to ten Players: starts, total points on a bar, points per game, the difference from the Player's usual (red when he scored more against this Manager), the Manager's record in those games and the Player's highest game (1000 px and wider). Below 700 px a list |
| Trades: tiles | Trades made, the record (won, lost, even), net Initial WAR and, in dynasty, net Full Chain WAR, each with its rank among the Managers who have traded |
| Trades: Trade Partners | A row for each Manager traded with, most trades first: trades, record and the net margin on a bar from the centre |
| Trades: Best Trades and Worst Trades | The three largest margins among trades won and among trades lost; each row opens the trade on the History page |
| Trades: Every Trade | Newest first: date, the other side, what was received and given, Initial WAR, Full Chain WAR (dynasty), the result with its margin, and the size of the trade tree. Season and With pickers limit the rows. Below 1000 px each trade is a stacked row; below 700 px 10 rows, then "Show all". A Manager with no trades has the tiles and one line |
| Drafts: tiles | Picks made, WAR against the slot with its rank over all drafts, hits, busts, steals and reaches |
| Drafts: Class by Class | A cell for each draft the Manager took part in, tinted blue or red by its total against the slot; a draft whose grading window is still open reads "Still moving" |
| Drafts: Every Pick | Season, pick, position, Player, WAR, the WAR expected at the slot, the difference on a bar and the marks (Hit, Bust, Injured, Steal, Reach, and KE for a kept Player in redraft). It opens on all drafts for a Manager with 30 picks or fewer, else on the latest draft. At 700 px and wider it is a box of 12 rows that scrolls on its own; the headings sort and the Season and Position pickers limit the rows. Below 700 px it is a list with a Sort picker: 15 rows, then "Show all" |
| Drafts: Best Picks and Worst Picks | The three highest and three lowest picks by WAR against the slot |

The address holds the view: `league`, `manager` and `tab` (`h2h`, `players`, `records`, `trades` or `drafts`; Overview is left out). The pickers, the order and "Show all" on the Trades and Drafts tabs are not kept in the address. A `manager` that matches no Manager of the shown league shows one line and a link to the wall. `history.html?manager=<id>`, the address of the former Manager card this page replaced, opens the club page.

## 5. Manager Names on Other Pages

A page writes a Manager's name with the Manager's Sleeper user id (`managerHtml` in `site/next/names.js`). At 700 px and wider the name becomes a link to the club page in the shown league. Inside a card that is itself a link (a Home or Week game card) the name opens the club page and the rest of the card opens the game. Inside a button the name stays plain text. Below 700 px names are plain text and the club pages are reached through the Managers tab. Names inside sentences, pickers, pictures (the movement chart) and the draft board's coloured bands are not links, nor is a Manager's name written right under a Player's linked name in a compact list (the two would be too close to pick).

## 6. Text Fit

Every piece of text on the wall and the club page stays inside its card, clear of other text and whole, at 360, 390, 414, 440, 768, 1000 and 1280 px. `test_managers_text_fit` measures this in three browsers with the stored data, every tab, a former Manager, a redraft Manager, a Manager with no trades, a Manager in a first season (no trade and no graded pick), a Manager with no rival, and the longest values (a 20-character name, a 22-character Team Name, the longest Player name, the widest numbers and the most assets on every side of a trade) in a wider font. Rows scrolled out of a scroll box are not drawn and are left out of the overlap measure.

## Keeping This Document Current

Change this document and the diagram's generator together whenever a file the page reads, a calculation on the page, the rival rule, the lineup comparison, the report card's measures, Scored Most Against, a card on the Trades or Drafts tab, a view or the name link rules change. A change to how a trade or a pick is scored belongs in `docs/trades.md` or `docs/draft.md`. A change to the club tiers also updates `docs/roster-war.md` and `Calculations.txt` section 31.
