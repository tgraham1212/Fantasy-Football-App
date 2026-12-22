# How the Player Profile Works

Every Player with a WAR record in a league has a page at `player.html?id=<Player>`: a top bar and five tabs: Profile (six cards), Game Log, League Journey, Against Managers and Compare. It is one page for all 2,259 Players (1,028 dynasty, 1,231 redraft), drawn from one small file each.

The build works out every number ahead of time (ratings, percentiles, health, the sentence, the journey, the record against each Manager), so the page loads one file and does no arithmetic beyond adding up a Manager's listed games. Compare loads one more file for each Player picked. The formulas are in `Calculations.txt`. "Calc N" in the diagram means section N of that file.

A Player's name on any page opens his profile.

- **Code:**
  - `src/ffapp/player_profile.py`: the profile measures and the export;
  - `src/ffapp/player_journey.py`: the journey events, the stints they are checked against, and the record against each Manager;
  - `src/ffapp/export.py` writes the profile files after the hub files;
  - `site/player.html` and `site/player.js`: the page, its address state and loading;
  - `site/player-cards.js`: the top bar and the six cards;
  - `site/player-log.js`: the Game Log;
  - `site/player-journey.js`, `site/player-against.js` and `site/player-compare.js`: the League Journey, Against Managers and Compare tabs;
  - `site/player-text.js`: every word on the page, each with a copy ID;
  - `site/player.css`: the layout and its fit rules;
  - `site/medals.js`: the honour medals' drawings;
  - `site/names.js`: draws every Player name on the site and turns it into a link to the profile.
- **Runs:** `python -m ffapp build`, and the export at the end of every cold run, write `site/data/<league>/players/p/<id>.json` and `site/data/<league>/players/names.json`.
- **Tests:** `tests/test_player_profile.py` covers each measure and the export; `tests/test_player_journey.py` covers the journey and the record against Managers; `tests/layout/test_next_player.py` covers the page and its text fit, using `tests/layout/player_states.py` (the top bar's slot is checked as the page names it, Bench, IR slot, Taxi squad or In the lineup at, so the test holds whichever slot the Player has this week); `tests/layout/test_next_player_tabs.py` covers the three later tabs; `tests/layout/test_next_player_links.py` covers the name links.
- **Check on the built files:** `python -X utf8 tools/player_profile_check.py` compares every Player's journey with the weekly rosters and every started game with the Game Log (section 8).

## Diagram

![How the Player profile is made: sources, storage, calculations, the profile files and the Player page](images/player-profile/diagram.svg)

Read it left to right:
- a solid box is a record, committed to git and kept forever;
- a dashed box is rebuilt and never committed;
- column 5 is the Player page and the name links on every other page.

After changing a source, a stored path, a profile measure or what the page reads, redraw the diagram with `python -X utf8 tools/player_profile_diagram.py`. Its wording must match this document.

## 1. Where the Data Comes From

| Source | What it gives the profile | Limit |
|---|---|---|
| Hub files (Calc 33) | Weekly points, points per game, spread, WAR, MVP score, season WPA | WPA from 2026 |
| Stat lines | NFL numbers by week, the opponent, snaps | 2021 onward |
| NFL injury reports | IR, PUP and Out by week | 2021 onward |
| Weekly status files | Questionable and the current status | From Week 11 of 2026 |
| Stored matchups | Who held and who started him each week; playoff weeks | Every league season |
| Week files (Calc 13) | Exact lineup slot and WPA by week | 2026 onward |
| WAR by roster (Calc 31) | WAR on each Manager's roster and as a free agent, titles, club standing | None |
| Managers and draft exports (Calc 21, 25) | How he was acquired; the draft grade; picks and keeper seasons for the journey | Undrafted pickups have no grade |
| Stored transactions | Claims with their bids and failed claims, pickups, drops and trades, each with its time | Every league season; the dynasty league's startup draft is not stored |
| Trades export (Calc 28) | Each trade of the pick that later drafted him | None |
| Meaningful Games (Calc 23) | The games his record against Managers counts | Regular season and the bracket games that count |
| Awards export (Calc 32) | Awards and team places | Finished seasons |
| Player bios | Birth date, college, height, weight, rookie season | Defences have none |
| Sleeper's image server | Photo, or the team logo for a defence | Loaded by the visitor's browser |

## 2. Where It Is Stored

The profile stores nothing of its own. It reads `data/war/`, `data/stats/`, `data/injury-reports/`, `data/injuries/`, `data/leagues/` and `data/players/bios.json`. Nothing new is downloaded.

## 3. How It Is Calculated

Calc 34, except the journey and the record against Managers (Calc 35):

- **Floor and ceiling:** the 20th and 80th percentiles of his weekly points in the weeks he played. He beats his floor four weeks in five and reaches his ceiling one week in five.
- **Consistency:** his spread divided by his points per game. Smaller is steadier. Raw spread would mark every high scorer as unsteady.
- **Rating percentiles:** against the Players at his position with 6 or more weeks played that season. 100 is the best. A Player with fewer than 6 weeks keeps his values and has no percentile.
- **Tiers:** Elite from the 90th percentile, Strong from the 70th, Average from the 40th, Weak from the 15th, Poor below.
- **NFL numbers:** a list for each position (volume, efficiency, role), against the Players at his position with 6 or more games. A rate on too few tries is left blank.
- **Health:** one of five states a week (played, played while listed, out, injured reserve, bye or did not play) from the injury reports and the games he played.
- **Season rows:** one row for each Manager whose roster held him and one for his games as a free agent. They add up to his season.
- **Game lines:** one line a week. The regular season comes from the WAR record; the league's playoff weeks are added from the stored matchups and stat lines.
- **Season leads:** the measures in which he had the best value of the Players at his position with 6 or more weeks played: the highest points, points per game, WAR and stat columns, or the lowest interceptions thrown and points allowed. The Stats card draws them in blue and bold.
- **In a Sentence:** up to two facts, the first that apply in a fixed order of eleven rules. The build picks the facts; the page holds the words.
- **Compare percentiles:** season points and each stat total get a percentile against the same pool as the ratings; position rank takes his WAR percentile.
- **Journey (Calc 35):** one event for each pick trade, draft pick, keeper season, claim, pickup, drop, trade, honour and title, in time order. The weekly rosters are then walked as stints (runs of weeks on one Manager's roster). A stint that no stored event starts gets a stated event: an opening roster, a roster taken over by a new Manager, or a plain "joined"; one that ends with no drop or trade gets "left". A redraft roster emptied for the draft is not a change.
- **Record against Managers (Calc 35):** each Meaningful Game he started, by opposing Manager, with his matchup points, the Manager he played for and his team's result. The difference from his usual game is his points less his points per game that season, averaged over a Manager's games.

WAR, the ratings, the season rows and the health counts cover the regular season, as the WAR record does. Playoff weeks show in the Game Log and the health grid.

## 4. What It Produces

| File | Holds |
|---|---|
| `site/data/<league>/players/p/<id>.json` | One Player: identity, bio, Manager, how acquired, club standing, draft grade, honours, his journey, his record against each Manager, and for each season his totals, ranks, ratings, Compare percentiles, NFL numbers, sentence facts, season rows and game lines |
| `site/data/<league>/players/names.json` | Every Player's id, name, position and NFL team, for Find a Player |

Each league's `players` entry in `site/data/index.json` gains `profiles` with the name list's path and the count. The files total about 22 MB over both leagues; the largest is 32 kB.

## 5. Where It Shows

| Part | Shows |
|---|---|
| Top bar | Photo, name, position, NFL team, age, size, season of experience, Manager and Team Name, this week's status and slot, a medal for each honour, Find a Player |
| Personal Details | Twelve rows; a detail the data lacks shows a dash |
| Fantasy Ratings | Points per game, floor, ceiling, consistency, WAR, WPA and weeks played, each with its value, percentile bar and tier in words |
| Summary | Season WAR, ranks, MVP race, career WAR, draft grade, one entry for each honour with the seasons he won it ("'21, '24 Championship MVP"), In a Sentence |
| Percentile Rankings | His position's NFL numbers with their percentiles |
| Status and Health | Current status, games missed, weeks on injured reserve, and one square a week for every season |
| Stats | Seasons (a row for each Manager and for free agent weeks, a Season total row when there are several, season leads in blue) and Games (his last three) |
| Game Log | Every week of a season with opponent, slot, points, his rank at the position that week, stat line and WPA; a filter for all weeks, the regular season or the playoffs |
| League Journey | Every event in the league, oldest first, under a heading for each season; a trade, a draft pick and a title link to the page with the detail; a claim shows its bid and the other bidders; an honour carries its medal; an unrecorded change says so |
| Against Managers | One row for each Manager he started against, over every season: starts, points with a bar, points per game, the difference from his usual game and his team's record. A heading sorts; a row opens its games; fewer than 3 starts is marked a small sample |
| Compare | Three columns after the Baseball Savant comparison tool: the Player in the middle, a picked Player on each side (the same comparison group, or himself in another season), each with a season picker. Rows in the groups Value, Scoring and Stats. Each cell is a bar with the value in a bubble at its end; the bar's length and colour are the percentile at his position that season; the best value in a row is bold |

- **The address** holds what is shown: `id`, `tab` (`profile`, `log`, `journey`, `against` or `compare`), `season`, `weeks` (the Game Log's filter), `sort` (the Against Managers order) and `vs` (Compare's outer columns as `<left>,<right>`, each empty or `<id>` or `<id>:<season>`).
- **The season picker** shows on Profile and Game Log. The journey and the record against Managers cover every season, and Compare has a picker in each column.
- **Comparison groups:** quarterbacks; running backs, wide receivers and tight ends together; kickers; defences. A Player of another group named in the address is left out.
- **Compare's colours:** `--pct-low` at percentile 0, `--neutral` at 50 and `--better-3` at 100, mixed in OKLab at one lightness so the bubble's dark text keeps 4.5:1 at every step (`tests/test_colour_contrast.py`).
- **Wide and narrow:** four cards in a row from 1160 px, two from 700 px, one column on a phone with Fantasy Ratings first and Personal Details behind a row. Below 1000 px the stat tables become rows that open their stat line on a tap.
- **Explanations** sit behind a "?" beside each measure.
- **A photo that does not load** is replaced by a drawn placeholder of the same size.
- **Medals** are original drawings at 32 px in three tiers, told apart by metal: gold crests for the Major awards (Champion, MVP, Championship MVP, First Team, Rookie of the Year), silver coins for the Secondary (Second Team, Semi-Finals MVP), and a coin in its own colour for each of the rest. Each has its own motif and field colour, and its name as its tooltip and spoken name. The choices are on canvas board R12-HonourIcons-2.

## 6. Player Names Link Here

`site/names.js` draws every Player's name on the site. A page passes the Player's id with the name, and the module turns the name into a link once it is in the page:

- at 700 px and wider, a name outside any link becomes a link to `player.html` with the shown league. On a phone names stay plain text, so list rows keep their height (a link in every row would need its own 48 px tap area);
- a name inside a card that is itself a link (a trade row, a game card) stays plain text that opens the profile on a click or tap, because a link cannot hold a link. The rest of the card opens what it opened before;
- the name's text and its fitting (full name, short form when it does not fit, never cut off) are unchanged.

Names written inside a sentence (a recap line, a record card's caption) are not links.

## 7. Text Fit

The profile meets the Players hub's three fit requirements (text inside its card, clear of other text, shown whole), measured with `tests/layout/textfit.py` for a running back, a quarterback with injuries, a defence and a Player with a few games, and again with the longest stored values and the wider font, at seven widths in Chromium and two each in WebKit and Firefox. See `docs/players-hub.md` for how the measuring works.

## 8. Checks Against Other Records

`tools/player_profile_check.py` reads the built files and reports, for each league:

- the journey events by kind and the unrecorded changes by kind. On 2026-12-07: 160 opening rosters, 76 roster takeovers and 2 others in dynasty; none in redraft. A rise means the stored transactions miss something new;
- every stint of the weekly rosters that begins with no journey event. There should be none, and the tool exits with status 1 if there is one;
- every started game whose points differ from that week's game line by more than 0.05 (the game line's rounding), and every game with matchup points and no game line. On 2026-12-07: 5 and 27 of 16,740 games, all kickers and defences.

The page tests add a third check: a Compare value equals the same value in that Player's own file.

## Keeping This Document Current

Update this document and redraw its diagram in the same change that touches a file registered for it in `tests/test_feature_docs.py`: a new measure in the profile file, a new card or tab, a new journey event kind, a change to a pool or a tier, or a change to how names become links. The hub is described in `docs/players-hub.md`; the page's place among the other pages is in `docs/next-site.md`.
