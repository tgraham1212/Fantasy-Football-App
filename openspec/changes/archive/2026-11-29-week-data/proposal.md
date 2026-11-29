# Proposal

## Why

The new Week page (canvas boards R4-Week, R4-WeekFinal and R4-WeekStates) needs two things the week files do not give it today:
- **Bench, IR and taxi points for the week.** The boards show each team's bench, IR and taxi groups with that week's points. The week files carry only the starters, so the board fell back to season points per game.
- **Win probability added for every starter.** The final-week board showed bars for only two Players.

Inspection of the data found that the second problem is a bug, not a missing calculation:
- Weeks 1 to 10 of 2026 already carry win probability added for every starter.
- Week 11's committed record also has it for every starter (8 of 8 per team).
- The derived file still holds the views from the last live refresh, in which only the Players locked at that moment have a value (9 of 92 rows in the dynasty league).
- Views are built once and never rebuilt (`games.py`: `stored.get("views") is None or force_records`). The build cache carries the live views forward, so every week that is live while the site refreshes ends this way.

This is the second change of the build-beside plan. It is backend only and additive: the current site keeps working unchanged, and `next-week-live` builds on it.

## What Changes

- **Views rebuilt when a week closes.** A finished week whose stored views are still the live ones (Actual view source `live`) gets its views rebuilt from the record on the next run.
  - Its Actual view then carries every starter's win probability added, as weeks 1 to 10 already do.
  - This also fixes the current site's Games tab for those weeks.
- **Roster groups recorded.** While a week is current, each run records every team's IR and taxi Players in that week's committed game file. Once the week is final, the record is kept as it is.
  - Sleeper's matchup rows already list every rostered Player with points, IR and taxi included. What is lost today is which group a Player was in, because `rosters.json` holds only the current roster.
- **Bench groups exported.** Each team in a week file gains a `bench` list. Each row has the Player, position, group (`bench`, `ir` or `taxi`), points and game status:
  - final weeks: Sleeper's points;
  - the live week: points so far and game status;
  - later weeks: Projections and kickoff times.
  - Groups follow the league's roster settings, so the redraft league never shows a taxi group.
- **Earlier weeks.** Weeks 10 and 11 of 2026 get their groups from the git history of `rosters.json`, a one-time backfill; git holds roster history only from 2026-11-13.
  - Weeks 1 to 9 have no record of who was on IR or taxi.
  - Taxi can still be filled in. The league's rules keep a Player on the taxi squad from the day he joins the roster, so anyone on a taxi squad now was on it in every week he was on that roster this season. The export fills those weeks from the current taxi squads, which needs no new record.
  - IR can't be rebuilt. Those Players export in the Bench group, and the team's IR group is marked unknown, so the page does not invent one.
- **No change to the calculation.** Win probability added (Calculations.txt section 13) is unchanged. The board's "start and end win probability" note is met by the existing per-starter value: the bars need only the change, and the record already holds the margin it is computed from.

## Capabilities

### New Capabilities
- `week-files`: what each week's site data file holds for the Week page. Starts with the bench groups: 2.11 to 2.11.3, including 2.11.2.2, taxi Players for the whole season. At cutover the export requirements 2.2 to 2.2.2 move here from `games-page`, because `games-page` retires with the old site.

### Modified Capabilities
- `game-predictions`:
  - adds 2.6.3: roster groups are recorded in the committed week file;
  - adds 2.7.3.1: a finished week's views are rebuilt from the record when the stored views are still the live ones.
- `win-probability-added`: adds 2.9.6.1: every starter with a score in a finished week's Actual view carries his win probability added.
- `data-storage-tiers`: 6.1 lists the game files' roster groups among the committed records.

### Requirements This Change Replaces
None. The current site's `games-page` requirements stay in force. 2.1.12 (win probability added shown) starts passing for weeks that were live during a refresh, which it does not do today.

## Impact

- **Changed code:**
  - `src/ffapp/games.py`: records the groups and rebuilds the views when a week closes.
  - `src/ffapp/games_export.py`: the `bench` list.
  - `src/ffapp/store.py`: only if the game file split needs the new key named.
- **New tests:** in `tests/test_games.py`, `tests/test_games_export.py` and `tests/test_wpa.py`.
- **One-time tool:** `tools/backfill_roster_groups.py` reads the git history of each league's `rosters.json` and writes groups for the 2026 weeks it covers.
- **Data:**
  - Committed game files gain a `groups` key, so the first run after deploy commits one change per current week.
  - Site week files grow by about 13 rows per team.
- **Feature docs:**
  - `docs/simulation.md` registers `games.py`;
  - `docs/games-page-states.md` registers `games_export.py`.
  - Both get a short section, and their diagrams are redrawn.
- **Current site:** the Games tab now shows win probability added for every starter in weeks that were live during a refresh. It ignores the new `bench` field.
- **Not in this change:**
  - Week files for earlier seasons (the Week page's season switch). Today only the current season has game files; that backend work is left for before `next-week-final`.
  - Any page code.
- **Context budget:**
  - files read: about 35k tokens (`games.py` 250–450, `games_export.py`, `views.py` 220–300, the three spec sections, the relevant tests);
  - files written: about 15k.
