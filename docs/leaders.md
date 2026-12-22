# How the Points Leaders Work

Each league's points leaders are the Players who scored most at each position the league can start, this week
and this season, by the league's own scoring. Every NFL Player counts, free agents included. The site
shows them in a strip under the header on every page (1000 px and wider) and as the top
Players beside a finished week's recap. This document follows the data from where it comes from to where it
shows. The formula is in `Calculations.txt`. "Calc N" in the diagram and below means section N there.

- **Code:**
  - `src/ffapp/leaders.py`: positions, points, lists and where each leader was (`leaders_export`);
  - `src/ffapp/export.py`: `export_site` writes the file and lists it in `index.json`;
  - `src/ffapp/hot.py`: `bundle_files` puts the file in the live bundle;
  - `site/leaders.js` and `site/leaders.css`: the strip;
  - `site/week-recap.js`: the recap's top Players.
- **Runs:** `python -m ffapp build`, and the export at the end of every cold run, write `site/data/<league>/leaders.json`. Every hot run rebuilds it from the week's fresh stat lines and carries it in the live bundle, so the lists follow the scores during games. See `docs/refresh-modes.md` for when the runs happen.
- **Tests:**
  - `tests/test_leaders.py`: the file, the startable positions, free agents, where a leader was and ties;
  - `tests/test_hot.py`: the bundle carries the file (`test_bundle_carries_the_leaders`);
  - `tests/layout/test_next_leaders.py`: the strip on every page, the turn from week to season, before kickoff, pause and stop, the label, reduced motion, the dots and tooltips, and live updates. The built file turns between two lists only from a week's first kickoff to its last game, so these tests and the Home row of the control check serve it with the week under way (`tests/layout/leaders_states.py`; before Thursday the latest week's rows stand in);
  - `tests/layout/test_next_week_final.py`: the recap's top Players (`test_top_players`) and the season table's columns kept in view (`test_season_table`).

## Diagram

![How the points leaders are made: sources, storage, positions, points and lists, the leaders file and where it shows](images/leaders/diagram.svg)

Read it left to right:
- A solid box is a record, committed to git and kept forever.
- A dashed box is rebuilt and never committed.
- The arrows in column 3 are the order of the calculations.

After changing a source, a stored path, a calculation or where the leaders show, redraw it with `python -X utf8 tools/leaders_diagram.py`. Its wording must match this document.

## 1. Where the Data Comes From

| Source | What it gives the leaders | Fetched |
|---|---|---|
| Sleeper: Stat Lines (Calc 2) | Every NFL Player's stats each week, free agents included | Every cold run; the live week by every hot run |
| Sleeper: League Data | Scoring, lineup slots, each week's matchups (starters and roster Players), the rosters | Every cold run; the live week by every hot run |
| NFL Scoreboard | Whether the current week's first game has kicked off | Every cold and hot run |

## 2. Where It Is Stored

| Data | Path | Tier |
|---|---|---|
| Stat lines (Calc 2) | `data/stats/<season>/week_NN.json` | Record |
| League data | `data/leagues/<league>/<season>/` (`league.json`, `rosters.json`, `matchups/week_NN.json`) | Record |
| Scoreboard | `data/nfl/<season>/week_NN.json`; a fresher copy in `data/nfl-live/` during a hot run | Record (the live copy is rebuilt) |

## 3. How It Is Calculated

1. **Positions (Calc 36).** The positions the league's starting slots can hold, in the order QB, RB, WR, TE, K, DEF. A flex slot opens the positions it takes; bench, taxi and injured reserve open none. The dynasty league has no kicker slot, so its lists have no kickers.
2. **Points (Calc 36).** Every stored stat line at those positions, scored under the league's scoring in force that week (Calc 1). Points are worked out from the stat lines rather than read from Sleeper's matchups, so free agents get points too. On 2026 week 13 every rostered leader agreed with Sleeper's matchup points exactly.
3. **Lists (Calc 36).** For each week, the 5 highest at each position; for the season, the 5 highest sums up to the current week. Players level to 0.01 go by name.
4. **Where each leader was (Calc 36).** From that week's matchups: started by a Manager, on a Manager's roster but not started (taxi and injured reserve count here too), or on no roster. The season list uses the latest stored week.

## 4. What It Produces

| Output | Path | Tier |
|---|---|---|
| The leaders file (Calc 36): positions, current week, whether it has kicked off, every week's lists and the season's | `site/data/<league>/leaders.json`, listed in `site/data/index.json` as the league's `leaders` | Rebuilt (derived data, deployed with the site) |
| The same file in the live bundle | Cloudflare KV, one key | Rebuilt by each hot run |

## 5. Where It Shows

| Page | What it shows | Reads |
|---|---|---|
| Every page, 1000 px and wider (`site/leaders.js`) | The leaders strip: the week's leaders scroll through once, the label turns to the season's leaders, which scroll through once, and it turns back. Before the week's first kickoff and in the off-season only the season's list shows. A Manager-colour dot, or a hollow gold dot for a free agent, with the Manager's name or "Free agent" in the tooltip. It stops under the pointer and keyboard focus, has a pause button held for the browser tab, and its label switches lists. Under reduced motion nothing moves and the list scrolls by hand | The leaders file, through the live bundle when it is newer |
| Week tab, finished weeks (`site/week-recap.js`) | The week's top 3 Players at each position beside the season table (under it below 1000 px), each with points and the Manager, tagged Bench or Free agent | The leaders file |

## Keeping This Document Current

Whenever a source, a stored path, the positions, the points, the lists or where the leaders show changes, update these together:
- this document;
- the diagram's generator;
- `Calculations.txt` section 36.
