# How the Season Awards and Player Bios Work

Each season of each league gets a set of awards: a Most Valuable Player, two All-Fantasy teams, a Rookie of the Year and an All-Rookie Team, a Comeback Player, a Most Improved Player, a 12th Man, a Championship MVP, a Semi-Finals MVP for each semi-final, and a Manager of the Year. For the season in progress the same lists are **races**: the five leaders and the gap between first and second.

The awards need two things no earlier feature stored: which season was each Player's first, and his age. Both come from the **Player bios**, a small record cut from Sleeper's Player list.

Everything is computed at build time into one file per league. This document follows the data from where it comes from to where it shows. The formulas are in `Calculations.txt`. "Calc N" in the diagram and below means section N there.

- **Code:**
  - `src/ffapp/awards.py`: every award's rule, the races, the honours index and the export;
  - `src/ffapp/bios.py`: the bios record and the rookie seasons;
  - `src/ffapp/export.py` writes the awards file; `src/ffapp/cli.py` saves the bios in the snapshot step;
  - `tools/awards_analysis.py` prints every award's leaders, with the rule variants, as a CSV.
- **Runs:** `python -m ffapp build`, and the export at the end of every cold run, write `site/data/<league>/awards.json`. The snapshot step of a refresh saves the bios at most once in 7 days. See `docs/refresh-modes.md` for when those run.
- **Tests:** `tests/test_awards.py` covers each award's rule, the credit, the races and the export; `tests/test_bios.py` covers the bios record, the weekly gate and the rookie seasons.

## Diagram

![How the season awards are made: sources, storage, calculations, the awards file and the pages that will read it](images/player-awards/diagram.svg)

Read it left to right:
- a solid box is a record, committed to git and kept forever;
- a dashed box is rebuilt and never committed;
- the arrows in column 3 are the order of the calculations.

After changing a source, a stored path, an award's rule or what reads the file, redraw the diagram with `python -X utf8 tools/player_awards_diagram.py`. Its wording must match this document.

## 1. Where the Data Comes From

| Source | What it gives the awards | Fetched |
|---|---|---|
| Player WAR (Calc 16) | Season WAR, games, points, the replacement level of each position and the opponent spread | Every cold run's WAR step |
| Sleeper: League Data | Weekly matchup rosters, starters and Player points; the winners bracket | Every cold run |
| Sleeper: Player List | Birth date, college, height, weight, jersey number and years of experience | Downloaded by every snapshot step for the injury statuses; the bios are cut from it once in 7 days, with no extra request |
| The build's other exports (Calc 21, 25, 28, 31) | Roster WAR, trades, draft and managers (moves), made earlier in the same build | Every build |

## 2. Where It Is Stored

| Data | Path | Tier |
|---|---|---|
| WAR files (Calc 16) | `data/war/<league>/<season>.json` | Record |
| League data | `data/leagues/<league>/<season>/` | Record |
| Roster groups (IR and taxi by week, from Week 10 of 2026) | `data/games/<league>/<season>/` | Record |
| Player bios | `data/players/bios.json` | Record |

The bios file holds `saved_at` and one entry per fantasy Player. A Player who leaves Sleeper's list keeps his bio. His **rookie season** is the season of the save minus his years of experience, set the first time it is known and never changed. A Player with no bio takes his rookie season from the first league draft that lists him with zero years of experience.

## 3. How It Is Calculated

All of this is Calc 32.

1. **MVP score.** For each quarterback, running back, wide receiver and tight end: his WAR minus the mean WAR of his position's starter pool, divided by that pool's standard deviation. The pool is the best WARs at the position other than his own; its size is the position's starting slots times the number of teams (12 quarterbacks and tight ends, 24 running backs and wide receivers today). The highest score is the Most Valuable Player; the higher WAR wins a tie.
2. **Teams and season awards.**
   - **All-Fantasy:** the league's starting slots filled by WAR, position slots first and flex slots from the Players left; the first team chooses before the second.
   - **Rookie of the Year:** the best WAR in a rookie season. **All-Rookie Team:** the most points at one quarterback, two running backs, two wide receivers and a tight end.
   - **Comeback Player:** the best WAR among Players with 8 or fewer games the season before and a 1.0 WAR season on record.
   - **Most Improved:** the largest WAR gain, third season or later, with 10 or more games in both seasons; the Comeback Player is left out.
3. **12th Man and playoff MVPs.** Both use points above the position's season replacement level.
   - **12th Man:** the sum over a Player's bench weeks, with a week below the level counting as zero. A bench week is a week on a Manager's roster outside the lineup, the IR slot and the taxi squad.
   - **Championship MVP and Semi-Finals MVPs:** the winning side's best starter, unless a losing-side starter leads him by 15.0 points or more.
4. **Manager of the Year.** Four parts in WAR, added up: lineup choices (points times the season's wins per point), trades (WAR received minus WAR given, from each trade's week), draft picks (WAR on the roster minus the slot's expected WAR) and pickups (WAR in the starting lineup after each add, that season; a backup held on the bench costs nothing). Wins and losses sit beside the total.
5. **Credit and races.** A season-long award records the Manager who held the Player in the last stored week; a playoff MVP records the Manager who started him. A season in progress lists five leaders and the gap, and its playoff awards are pending until their games are final.

Re-run `python -X utf8 tools/awards_analysis.py --out <file>.csv` after a build to see every season's leaders beside the variants each rule was chosen from.

## 4. What It Produces

| Output | Path | Tier |
|---|---|---|
| The awards file (Calc 32). Per season: status, the week it runs through, each award's five leaders with scores and credited Managers, the All-Fantasy and All-Rookie teams, the playoff MVPs, every Manager's four parts and record, the bench weeks with groups on record and the wins-per-point rate. Per Player: the awards he has won in finished seasons | `site/data/<league>/awards.json` | Derived |

## 5. Where It Shows

| Page | What it shows | Reads |
|---|---|---|
| `/next/` Players, Awards sub-tab (built; see `docs/players-hub.md`) | The award races or winners, the Playoff Awards, Manager of the Year and the All-Fantasy teams | `site/data/<league>/awards.json` |
| `/next/` Player profile (next-players-b, to come) | A Player's honours, age and bio line | `site/data/<league>/awards.json`, and the bios through that change's per-Player files |
| `/next/` Manager pages (next-managers, to come) | Manager of the Year and the awards credited to a Manager | `site/data/<league>/awards.json` |

The Players page reads the file now; the other two pages are still to come. The hub's own build step takes the MVP score for every Player from the same function (`src/ffapp/players_hub.py`).

## Keeping This Document Current

Change this document, the diagram's generator and `Calculations.txt` section 32 together whenever a source, a stored path, an award's rule, the bios record or what reads the awards file changes.
