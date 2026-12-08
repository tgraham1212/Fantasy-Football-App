# How the Managers Tab Works

The Managers tab at `/next/managers.html` has two views. Without a Manager in the address it is **the wall**: a card for each current Manager in standings order, and former Managers below in grey. With `manager=<Sleeper user id>` it is that Manager's **club page**: a top bar in the Manager's colour and six tabs, of which Overview and Head to Head are built. Players and Records come with next-managers-b; Trades, Drafts and the Manager awards with next-managers-c.

There are 28 club pages: 12 current and 4 former Managers in dynasty, and 12 current Managers in redraft.

The build works out every number ahead of time. The page reads files that already existed before the tab was built and calculates only two things: a Player's rank at his position within the Players hub file, and the head-to-head titles. The formulas are in `Calculations.txt`. "Calc N" in the diagram means section N of that file.

A Manager's name on any `/next/` page opens the club page.

- **Code:**
  - `site/next/managers.html` and `site/next/managers.js`: the page, its address state, loading, the top bar, the tabs and the picker;
  - `site/next/managers-wall.js`: the wall;
  - `site/next/managers-overview.js`: the Overview tab's cards;
  - `site/next/managers-h2h.js`: the Head to Head tab;
  - `site/next/managers-text.js`: every word on the page, each with a copy ID;
  - `site/next/managers.css`: the layout and its fit rules;
  - `site/next/medals.js`: the Champion and Toilet Bowl medals;
  - `site/next/names.js`: turns every Manager name on `/next/` into a link to the club page;
  - `src/ffapp/managers.py`: the Manager file, with the rival rule;
  - `src/ffapp/roster_war.py`: the club tiers (`docs/roster-war.md`).
- **Runs:** nothing of its own. `python -m ffapp build`, and the export at the end of every cold run, write the files the page reads.
- **Tests:** `tests/layout/test_next_managers.py` covers both views, every card and the text fit, using the states in `tests/layout/managers_states.py`; `tests/layout/test_next_manager_links.py` covers the name links on every page; `tests/test_managers.py` covers the rival rule and checks the head-to-head records against each other; `tests/test_roster_war.py` covers the club tiers.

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

The page reads six files, all derived data that the build rewrites and git does not hold:

| File | Used for | Loaded |
|---|---|---|
| `site/data/<league>.json` (the league file) | Place, record and Playoff Forecast on the wall and in This Season; the Forecast after each week | Both views |
| `site/data/<league>/managers.json` (the Manager file) | Everything else on the wall and the top bar; the roster; This Season's last result and next game; Every Season; Head to Head | Both views |
| `site/data/<league>/roster-war.json` | Club Legends | A club page |
| `site/data/<league>/players/<season>.json` (the Players hub file) | The roster's season WAR and position rank | A current Manager's club page |
| `site/data/<league>/schedule.json` | The next meeting with the rival | A current Manager's club page |
| `site/data/<league>/records.json` | A former Manager's points difference and last places | A former Manager's club page |

The records behind them are the league data in `data/leagues/`, the Forecast records in `data/odds/` and the WAR files in `data/war/`.

## 3. How It Is Calculated

1. **Manager history (Calc 19).** The build works out each Manager's all-time record, final places, playoff seasons, last five results and the record against every other Manager.
2. **The rival (Calc 19).** The rival is the Manager set in the league configuration (redraft), or else the nemesis: the opponent with the lowest win rate over at least 5 games, ties broken by the larger points deficit. It was 4 games until 2026-12-08.
3. **ELO (Calc 15).** One rating a Manager, updated after every game.
4. **Club tiers (Calc 31).** Legend, Icon and Favorite are counted by seasons. The file also marks a pair one elite season from a higher tier; the page does not show it (owner, 2026-12-08). The rules are in `docs/roster-war.md`.
5. **On the page:**
   - **Position rank:** a Player's rank at his position by season WAR among the Players in the hub file.
   - **WAR bar:** from the centre, right for a positive WAR and left for a negative one, full at 1.5 wins.
   - **Every Season point:** height on the chart = (place − 1) / (teams − 1), with 1st at the top.
   - **Overview columns:** from 1160 px the page has two columns. A roster of 18 or more Players (dynasty) has Club Legends beside it; a shorter one (redraft) has Club Legends across the page below. Measured on all 24 current Managers, the columns end within 228 px of each other.
   - **Head-to-head titles:** win rate = (wins + half the ties) / games. The favourite opponent has the highest and the toughest the lowest, among opponents met 5 or more times, ties broken by points difference. Most played is the most games, with every tied opponent named. One qualifying opponent is the favourite at a win rate of .500 or better and the toughest otherwise.
   - **Small sample:** a pairing with fewer than 5 games is muted and marked, and cannot take a title.
   - **Next meeting:** the first week still to play in which the two meet.

The build tests check the head-to-head records against each other: every pair's record equals its opposite with wins and losses swapped and points for and against swapped, and over a league wins equal losses.

## 4. What It Shows

| View | What a visitor sees |
|---|---|
| The wall | A card for each current Manager, in standings order: colour, place, name, Team Name, last five results, record, Playoff Forecast, ELO and all-time record. Former Managers follow under their own heading, in grey, with their seasons and record. Below 700 px the wall is a list with place, colour, name, last five results, record and Playoff Forecast |
| Top bar | A band in the Manager's colour, the logo, the name, the Team Name and first season, a Champion medal for each title and a Toilet Bowl medal for each toilet bowl, then the all-time record, playoff appearances, ELO and rival |
| Tabs and picker | Overview and Head to Head open; Players, Records, Trades and Drafts are greyed out until they are built. The picker lists every Manager, current first, and keeps the open tab. "All Managers" returns to the wall |
| Overview: Roster | The whole roster in the groups starters, bench, injured reserve and taxi squad. A starting slot is drawn in its position's colour and FLEX in the three it can hold; an injured reserve slot is tinted red and a taxi slot gold; a bench slot is plain. Each Player has his NFL team, injury status, position rank, season WAR on a bar and points per game. In the redraft league a keeper-eligible Player has a gold KE badge after his name (the words under his name on a phone) |
| Overview: This Season | Record, place, points for and ELO; the Playoff Forecast now and a line with one point for each forecast week; the last result and the next game with its win Forecast, each a link to that week |
| Overview: Every Season | A line of final places, 1st at the top, with a point a season: blue for a playoff season, grey for a missed one, a dashed ring for the season in progress, and the Champion or Toilet Bowl medal for a season that won one |
| Overview: Club Legends | Legends, Icons and Favorites with club WAR and seasons; "None yet" for an empty tier |
| Overview, former Manager | A summary in place of Roster and This Season: seasons, record, win percentage, final places, playoff appearances, points difference, last places and best Player |
| Head to Head | The rival with the record and the next meeting; the favourite, toughest and most played opponents; a row for every Manager ever met, ordered by points difference, with record, playoff record, the difference on a bar and the last meeting. Below 700 px a row opens to the playoff record and the last meeting |

The address holds the view: `league`, `manager` and `tab` (`h2h`; Overview is left out). A `manager` that matches no Manager of the shown league shows one line and a link to the wall. `history.html?manager=<id>`, the address of the former Manager card this page replaced, opens the club page.

## 5. Manager Names on Other Pages

A page writes a Manager's name with the Manager's Sleeper user id (`managerHtml` in `site/next/names.js`). At 700 px and wider the name becomes a link to the club page in the shown league. Inside a card that is itself a link (a Home or Week game card) the name opens the club page and the rest of the card opens the game. Inside a button the name stays plain text. Below 700 px names are plain text and the club pages are reached through the Managers tab. Names inside sentences, pickers, pictures (the movement chart) and the draft board's coloured bands are not links, nor is a Manager's name written right under a Player's linked name in a compact list (the two would be too close to pick).

## 6. Text Fit

Every piece of text on the wall and the club page stays inside its card, clear of other text and whole, at 360, 390, 414, 440, 768, 1000 and 1280 px. `test_managers_text_fit` measures this in three browsers with the stored data, a former Manager, a redraft Manager, a Manager in a first season, a Manager with no rival, and the longest values (a 20-character name, a 22-character Team Name, the longest Player name and the widest numbers) in a wider font.

## Keeping This Document Current

Change this document and the diagram's generator together whenever a file the page reads, a calculation on the page, the rival rule, a view or the name link rules change. A change to the club tiers also updates `docs/roster-war.md` and `Calculations.txt` section 31.
