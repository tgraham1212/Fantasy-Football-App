# How the Players Hub Works

The Players tab at `/next/players.html` is the central place for Player data: the award races, the All-Fantasy teams, every Player's standing, four charts and the Positions charts. It has four sub-tabs: Awards, Standings, Charts and Positions.

Most of what it shows was already built (the awards file, the WAR files, the positions files). The hub adds one small build step that gathers what no file held (weekly points, spread, season WPA, the MVP score for everyone, pickup lists, age curves) into one file a season, so the page loads one file instead of seventeen.

The page also carries a rule the earlier pages did not: its text must stay inside its card and clear of other text, and that is measured in a browser. The formulas are in `Calculations.txt`. "Calc N" in the diagram means section N of that file.

- **Code:**
  - `src/ffapp/players_hub.py`: the hub measures and the export;
  - `src/ffapp/export.py` writes the hub files after the awards file;
  - `site/next/players.html` and `site/next/players.js`: the page, its address state and loading;
  - `site/next/players-awards.js`, `site/next/players-standings.js`, `site/next/players-charts.js`, `site/next/players-positions.js`: one file a section;
  - `site/next/players-text.js`: every word on the page, each with a copy ID;
  - `site/next/players.css`: the layout and its fit rules;
  - `site/next/list.js` and `site/next/help.js`: the list controls and the "?" explanation, shared with History.
- **Runs:** `python -m ffapp build`, and the export at the end of every cold run, write `site/data/<league>/players/<season>.json` and `site/data/<league>/players/index.json`.
- **Tests:** `tests/test_players_hub.py` covers each measure and the export; `tests/layout/test_next_players.py` covers the page and the text fit, using `tests/layout/players_states.py` (data states) and `tests/layout/textfit.py` (the measuring).

## Diagram

![How the Players hub is made: sources, storage, calculations, the hub files and the Players tab](images/players-hub/diagram.svg)

Read it left to right:
- a solid box is a record, committed to git and kept forever;
- a dashed box is rebuilt and never committed;
- column 5 is the Players tab's four sub-tabs.

After changing a source, a stored path, a hub measure or what the page reads, redraw the diagram with `python -X utf8 tools/players_hub_diagram.py`. Its wording must match this document.

## 1. Where the Data Comes From

| Source | What it gives the hub | Fetched |
|---|---|---|
| Player WAR (Calc 16) | Each Player's weekly scores, games, points, season WAR and season-end Manager | Built from stored stats; nothing new is downloaded |
| Week files (Calc 13) | Each starter's WPA in a finished game | Built each run; 2026 onward |
| The build's managers export (Calc 21) | Every pickup with its WAR | Made earlier in the same build |
| The build's awards export (Calc 32) | The awards, read by the page as they are | Made earlier in the same build |
| Sleeper's Player list | Birth dates, through the Player bios | Saved weekly (see `docs/player-awards.md`) |
| Stat history | Weekly stat lines for 2009 to 2021; the age curves read 2012 on | Fetched once by hand: 2013 to 2021 for pick values (`python -m ffapp history-fetch`), 2009 to 2012 for the age curves (`python -m ffapp age-history-fetch`) |

## 2. Where It Is Stored

The hub stores nothing of its own. It reads `data/war/<league>/<season>.json`, the game records under `data/games/`, `data/players/bios.json` and `data/history/stats/`.

## 3. How It Is Calculated

All in Calc 33, except the MVP score (Calc 32):

- **Spread:** the standard deviation of a Player's points in the weeks he played. Weeks he missed are left out.
- **Season WPA:** his stored WPA summed over the season's finished games. Seasons before 2026 have none.
- **MVP score for everyone:** the awards file holds the five leaders; the hub file holds the score for every quarterback, running back, wide receiver and tight end, from the same function.
- **Age curves:** points per game by age for a typical Player at each position. For every Player with 8 or more games in two seasons running, take his change in points per game; average the changes at each age; add them up. An age needs 10 or more such Players, and a thin age ends the curve. The line is then set to the plain average at the age with the most Players (the anchor). Seasons run from 2012: the league's own, and before them the stat history scored with the league's rules. The stored 2009 to 2011 seasons are left out, because Sleeper kept only the Players of those years who went on playing, which would flatten the fall at older ages. Age is taken on 1 September.
- **Top pickups:** the five pickups with the most WAR in each season and in all seasons. A pickup's WAR counts every week on the adding Manager's roster.

## 4. What It Produces

| File | Holds |
|---|---|
| `site/data/<league>/players/<season>.json` | Every Player of the season: id, name, position, NFL team, Manager, games, points, points per game, WAR, MVP score, spread, WPA and points by week |
| `site/data/<league>/players/index.json` | The seasons, each Manager's name and colour, the pickup lists and the age curves |

Each league's entry in `site/data/index.json` gains `players`, which is empty when nothing was built; the page then says so.

## 5. Where It Shows

| Sub-tab | Shows | Reads |
|---|---|---|
| Awards | A card for each race (five leaders and the lead, or the winner once the season is final), the Playoff Awards, Manager of the Year, and the First, Second and All-Rookie Teams | `awards.json` |
| Standings | Every Player: games, points per game, WAR, MVP score, WPA and a strip of his points by week; filters, sorting, 10 rows then 25 more | The season's hub file |
| Charts | What a Roster Spot Is Worth, Steady or Streaky, Top Pickups, Age Curves | The season's hub file and the hub index |
| Positions | A chart a position, a row a Manager, a dot a Player, the replacement line | `positions/<season>.json` |

- **Wide and narrow:** at 700 px and wider, Awards, Standings and Charts are one scrolling page under one sub-tab, Overview, beside Positions. Below that there are four sub-tabs and each shows only its own section, and Awards shows one award at a time from a picker.
- **The address** holds what is shown: `tab`, `season`, `award`, and for the standings `pos`, `mgr`, `held`, `q`, `sort`, `dir`, `measure` and `rows`.
- **Explanations** sit behind a "?" beside each title and measure, not under it.
- **Dots** on Steady or Streaky and on Positions name their Player in a line under the chart, on hover and on tap. From the keyboard, Steady or Streaky takes focus and the arrow keys step through its dots; on Positions each Manager's row takes focus and the left and right arrow keys step through his Players (a whole chart is taller than a phone's screen, so it cannot be one focus target).
- **Steady or Streaky** draws the usual spread line (Calc 33): spread grows with scoring, so a dot above the line is streakier than usual for that scoring and a dot below it steadier. At most five names are written, each at the spot around its dot that covers the fewest other dots; a name that would cover more than one is left out.
- **Injured Players** on Positions are drawn as the red cross used on the Drafts tab; a hollow dot is a taxi squad Player.
- **Player names** on every sub-tab open the Player's profile (`docs/player-profile.md`).
- **Top Pickups:** side by side, the two lists share one set of rows, so each row is as tall as the row beside it.

## 6. Text Fit

Three requirements (players-page 3.8.13, 3.8.13.1, 3.8.13.2), each within 0.5 px:

1. text lies inside its card;
2. text shares no area with other text, chart labels included;
3. text is shown whole: no ellipsis, no clipping.

**How the page is built to pass** (`site/next/players.css`):
- every row is a grid; text columns can shrink to nothing and number columns are sized from the widest stored value;
- a Player's name stays on one line, then switches to its short form, then wraps; rows grow taller and nothing moves sideways;
- Manager names and notes wrap; pills and tags never shrink;
- charts are drawn at their real width, with margins sized from their tick labels and no words on the lines.

**How it is measured** (`tests/layout/textfit.py`): the test reads the drawn rectangle of every piece of text, not the box of its element, and reports each finding as a sentence ("… 3.1 px hidden by …").

**With what data** (`tests/layout/players_states.py`): once with the stored data, and once with the longest stored Player name (24 characters), defence and Manager name and the widest numbers in every slot, drawn with the wider font of the Linux test runner. Seven widths in Chromium, two each in WebKit and Firefox.

The check is itself checked: three pages with a planted fault must each fail it.

## Keeping This Document Current

Update this document and redraw its diagram in the same change that touches a file registered for it in `tests/test_feature_docs.py`: a new measure in the hub file, a new section or chart on the page, a change to the fit rules or to how fit is measured. The page's place among the other `/next/` pages is in `docs/next-site.md`; the awards' rules are in `docs/player-awards.md`.
