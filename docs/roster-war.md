# How WAR by Roster and the Club Score Work

A Player's WAR is earned week by week, so this feature credits each week to the Manager who had him that week. A Player traded in week 6 splits his season between two Managers. The **club score** then asks how much a Player meant to one Manager: the WAR he earned there, his seasons with the club, and the 1st, 2nd and 3rd place seasons he was part of.

The redesigned Manager pages will use it for "WAR earned on this roster" and Club legends, and History will use it for Players with the most titles. Everything is computed at build time into one file per league.

This document follows the data from where it comes from to where it shows. The formulas are in `Calculations.txt`. "Calc N" in the diagram and below means section N there.

- **Code:**
  - `src/ffapp/roster_war.py`: the credits, club score, tiers and export;
  - `src/ffapp/managers.py` supplies the weekly parts: `weekly_war`, `roster_weeks`, `started_weeks`, `roster_owners` and `bracket_places`;
  - `src/ffapp/export.py` writes the file;
  - `tools/club_tiers_analysis.py` reports what the tier rules, and candidate rules, give every pair.
- **Runs:** `python -m ffapp build`, and the export at the end of every cold run, write `site/data/<league>/roster-war.json`. See `docs/refresh-modes.md` for when cold runs happen.
- **Tests:** `tests/test_roster_war.py` covers the credits, shares, places, titles, club score, tiers and the export.

## Diagram

![How WAR by roster is made: sources, storage, calculations, the roster WAR file and the pages that will read it](images/roster-war/diagram.svg)

Read it left to right:
- a solid box is a record, committed to git and kept forever;
- a dashed box is rebuilt and never committed;
- the arrows in column 3 are the order of the calculations.

After changing a source, a stored path, a calculation or what reads the file, redraw the diagram with `python -X utf8 tools/roster_war_diagram.py`. Its wording must match this document.

## 1. Where the Data Comes From

| Source | What it gives WAR by roster | Fetched |
|---|---|---|
| Player WAR (Calc 16) | Each Player's weekly win probability and the season replacement level | Every cold run's WAR step |
| Sleeper: League Data | Weekly matchup rosters (`players`, which includes bench, IR and taxi, plus `starters`), league settings and the winners and losers brackets | Every cold run |

## 2. Where It Is Stored

| Data | Path | Tier |
|---|---|---|
| WAR files (Calc 16) | `data/war/<league>/<season>.json` | Record |
| League data | `data/leagues/<league>/<season>/` | Record |

## 3. How It Is Calculated

1. **Weekly WAR (Calc 16).** For each week a Player was active: his win probability minus the replacement level's. His season WAR is the sum of these.
2. **Roster credit (Calc 31).**
   - Each week's WAR goes to the Manager whose matchup roster held the Player that week, in any slot. This is the main figure.
   - The WAR from the weeks he was in that Manager's starting lineup is kept beside it.
   - Weeks on no roster, or weeks with no matchup roster stored, form his free-agent share.
   - Roster credits plus the free-agent share equal his season WAR.
3. **Season share and place (Calc 19, 31).**
   - **Season share:** the team's meaningful games played with the Player on the roster, divided by the team's meaningful games played. Meaningful games are the regular season, the winners bracket without the 5th place game, and in toilet bowl leagues the losers bracket without its 3rd and 5th place games. Consolation games never count.
   - **Place:** a Player carries the Manager's final place only if he was on that roster in the season's last stored week.
   - **Titles:** a Player's titles are the seasons he ended on the champion's roster.
4. **Club score and tier (Calc 31).** Each Manager-Player pair scores, over all seasons:
   - its roster WAR;
   - plus 0.5 × the season share;
   - plus a place bonus of 1.5, 1 or 0.5 for a 1st, 2nd or 3rd place season, times the season share and times the share of his regular-season roster weeks he started.

   DEF and K get a score but never a tier.
5. **Tiers by seasons (Calc 31, 32).** Since 2026-12-08 the club score does not set the tier. Each season of a pair is marked:

   | Mark | Meaning |
   |---|---|
   | Counted | On the roster for at least half of the team's meaningful games |
   | Solid | Counted, positive roster WAR, and a rank at his position (by season WAR) inside the league's starting spots: lineup slots at the position times teams, flex left out (12 quarterbacks, 24 running backs, 24 wide receivers, 12 tight ends) |
   | Elite | Counted, and positive roster WAR with a rank in the top third of the starting spots (top 4 or top 8), or an All-Fantasy First or Second Team place or MVP for that Manager |
   | Great | Counted, and elite, or MVP, First Team or Championship MVP for that Manager, or a title with him starting at least half his roster weeks |

   The pair takes the highest tier whose rule it meets:

   | Tier | Dynasty | Redraft |
   |---|---|---|
   | Legend | 3 counted and 3 elite seasons | 3 counted and 2 elite seasons |
   | Icon | 2 great seasons; or 4 counted seasons, 2 solid and 1.5 roster WAR | 2 great seasons; or 3 counted seasons, 2 solid and 1.0 roster WAR |
   | Favorite | 4 counted seasons with roster WAR above zero; or 2 counted seasons and an elite one; or a season with MVP, First Team or Championship MVP | The same, with 3 counted seasons for the first route |

   A pair that would reach a higher tier with one more elite season is marked with that tier. The awards are worked out from the roster WAR, and the tiers from the awards, so the build sets the tiers (`set_tiers`) after the awards file and then writes this file.

   The rules were chosen by the owner on 2026-12-08 (rule set B); the place bonus on 2026-11-29. The reasons and counts are in Calculations.txt section 31. Re-run `python -X utf8 tools/club_tiers_analysis.py` after a build to see what the rules and the other candidates give.

## 4. What It Produces

| Output | Path | Tier |
|---|---|---|
| The roster WAR file (Calc 31). Per Manager: season and all-season totals (also by position), each season's rank by its total among that season's Managers, and each Player with his season credits (WAR, started WAR, weeks, starts, games, team games, place, position rank, and the marks counted, solid, elite and great), totals, placings, club score, tier, the season counts behind it and the tier one elite season away. Per Player: each season's WAR, roster split and free-agent share, and his titles. Also the league's tier rules and starting spots, and each season's last scored week | `site/data/<league>/roster-war.json` | Rebuilt (derived data, deployed with the site) |

## 5. Where It Shows

| Page | What it will show | Reads |
|---|---|---|
| `/next/` Manager club page (`docs/manager-club-page.md`) | Overview: Club Legends in Legend, Icon and Favorite tiers. Players tab: WAR by Position (the all-season totals) and WAR Earned on This Roster (every Player's season credits, weeks and total, with each season's roster rank in its heading) | `site/data/<league>/roster-war.json` |
| `/next/` History (next-history-a) | Players with the most titles | `site/data/<league>/roster-war.json` |
| `/next/` Player profile (`docs/player-profile.md`) | Club standing with the current Manager | the Player's profile file, built from this one |

The current site's Player WAR page still credits each season to the end-of-season Manager.

## Keeping This Document Current

Change this document, the diagram's generator and `Calculations.txt` section 31 together whenever a source, a stored path, a WAR-by-roster calculation, the tier rules or what reads the file changes.
