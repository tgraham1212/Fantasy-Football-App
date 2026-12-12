# How the Weekly Recap Works

Once a week is final, the redesigned site writes a recap of it: a lead story and two more, six awards,
the league records the season now holds, the season's best Player games and how every Playoff Forecast
moved. Python finds the facts and chooses the stories. Templates on the site turn them into words, and
every template has a copy ID so the wording can be changed in `site-copy.txt`. This document follows
the data from where it comes from to where it shows. The formulas are in `Calculations.txt`. "Calc N"
in the diagram and below means section N there.

- **Code:**
  - `src/ffapp/recap.py`: findings, stories, awards, record band and movement;
  - `src/ffapp/export.py`: `write_recaps` and `season_forecasts`, which write the files;
  - `site/next/recap-text.js`: the templates;
  - `site/next/_recap-check.html`: a developer page, not linked, that prints every recap as text.
- **Runs:** `python -m ffapp build`, and the export at the end of every cold run, write `site/data/<league>/recaps/` after the week files and the records export. A file is rewritten only when more than its generation time changed. See `docs/refresh-modes.md` for when cold runs happen.
- **Tests:**
  - `tests/test_recap.py`: the findings, scores, stories, awards, tags, band, movement and files;
  - `tests/layout/test_recap_text.py`: every kind has a template, and the check page shows text for every finding and award with no empty values;
  - `tests/test_site_copy.py` and `tests/test_nomenclature.py`: the template wording.

## Diagram

![How the weekly recap is made: sources, storage, findings, stories and awards, the recap files and where they show](images/recap/diagram.svg)

Read it left to right:
- A solid box is a record, committed to git and kept forever.
- A dashed box is rebuilt and never committed.
- The arrows in column 3 are the order of the calculations.

After changing a source, a stored path, a calculation or where the recap shows, redraw it with `python -X utf8 tools/recap_diagram.py`. Its wording must match this document.

## 1. Where the Data Comes From

| Source | What it gives the recap | Fetched |
|---|---|---|
| Sleeper: League Data | Matchups, lineups and points; league settings and brackets | Every cold run |
| Season Simulation (Calc 9) | Each week's Playoff Forecast for every Manager | Every cold run |

## 2. Where It Is Stored

| Data | Path | Tier |
|---|---|---|
| League data | `data/leagues/<league>/<season>/` | Record |
| Season Forecasts (Calc 9): the Playoff Forecast after each week | `data/odds/<league>/<season>/asof_NN.json` | Record |
| Week files (Calc 22): scores, kickoff win probability, lineups with points and win probability added, lineup choices | `site/data/<league>/games/week_NN.json` | Rebuilt |
| League records (Calc 23): all-time weekly and Player lists | `site/data/<league>/records.json` | Rebuilt |

## 3. How It Is Calculated

1. **Findings (Calc 29).** Each finished week is checked for upsets, Forecast moves of 10 points or more (regular season), a first clinched or out, streaks of 3 or more, lineup choices worth 10 points or more, games decided by under 5 points, and the champion. Each finding is scored from 0 to 1 for how unusual it is.
2. **Stories (Calc 29).**
   - Findings are grouped by the Manager they lead with, so one Manager's upset and Forecast jump make one story.
   - A group scores its top finding plus half its second.
   - The highest group is the lead and the next two are the stories, so no Manager is featured twice.
3. **Awards and band (Calc 29).**
   - **Awards:** Top score, Lowest score, Best Player, Best lineup choices, Costliest Player and Closest game.
     - An award gets **League record** when it tops the matching all-time list as it stood after that week.
     - Otherwise, from week 4 on, it gets **Season best** when it beats every earlier week.
   - **Player record awards:** an extra award, only that week, for a starter who set his position's best game in league history (League record) or, from week 4, this season (Season best). Positions follow the league's lineup slots, so kickers count only where the league starts one.
   - **Records held:** the weekly league records whose first entry is from this season.
   - **Season-best Player games:** the season's best Player games, overall and at QB, RB, WR and TE.
   - **Movement:** every Playoff Forecast before and after the week.
   - **Season table:** every Manager's points, weekly rank and result for each week so far, with record and points for, so the Week page needs no other week file.

## 4. What It Produces

| Output | Path | Tier |
|---|---|---|
| A recap file per finished week of the current season (Calc 29): lead, stories, every finding, awards, records held, season-best Player games, movement and the season table | `site/data/<league>/recaps/week_NN.json` | Rebuilt (derived data, deployed with the site) |
| The recap index: the season, the weeks with a recap and the latest | `site/data/<league>/recaps/index.json` | Rebuilt |
| The recap text: one template per finding kind and award, two wordings for most headlines picked by season, week and kind | `site/next/recap-text.js` | Site code |

## 5. Where It Shows

| Page | What it shows | Reads |
|---|---|---|
| Recap check page (`/next/_recap-check.html?league=dynasty`), not linked | Every recap of the season as text, with every finding and its score | `site/data/<league>/recaps/`, the league export |
| Week tab at `/next/`, finished weeks (`site/next/week-recap.js`) | The recap above the games: lead and awards beside the movement chart, stories, the record line, and the season table with the week's top Players beside it (under it below 1000 px); the table's Record and Points columns stay in view while its weeks scroll | The same files, `recap-text.js` and the leaders file (`site/data/<league>/leaders.json`, [leaders.md](leaders.md)) |
| Home at `/next/` (planned in `next-home`) | A link to the latest recap | `recaps/index.json` |

## Keeping This Document Current

Whenever a source, a stored path, a finding, a score, the story choice, an award or where the recap shows changes, update these together:
- this document;
- the diagram's generator;
- `Calculations.txt` section 29.
