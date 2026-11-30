# Design

## Context

See proposal.md, "Why". Current state:

- **WAR files.** `data/war/<league>/<season>.json` gives each Player a `weekly` list: score and win probability per active week, regular season only. It also gives the season `constants` and `replacement` levels. A week's WAR is `p(week) − p(replacement)`.
  - `owner` is the end-of-season holder (the current holder in season), and `holders` lists everyone who held him.
  - The old site's Player WAR page reads `owner`.
- **`managers.py` already has the parts:**
  - `weekly_war()`: (season, week, player) → WAR for that week;
  - `roster_weeks()`: the timeline, and user → (season, week) → the set of Players in that roster's matchup roster;
  - `roster_owners()`: roster id → user per season;
  - `bracket_places()`: roster id → final place, or {} until the brackets are done.

  `trades.py` imports the same helpers.
- **Matchup rows** carry `players`, which is every rostered Player including bench, IR and taxi, and `starters`. Playoff weeks have matchup rows too, so the last stored week is the season's end.

## Goals / Non-Goals

**Goals:**
- One derived file per league that the next-history and next-managers changes read without re-deriving anything.
- Exact additivity: roster credits plus the free-agent share equal each Player's season WAR.
- Club score, with tiers at cutoffs the owner approves during apply.

**Non-Goals:**
- No page reads the file in this change.
- No change to the WAR files, `managers.json`, `trades.json` or the old site.
- No playoff-week WAR. WAR stays a regular-season measure.
- Career WAR and best-season WAR by Player (Record Book) come straight from the WAR files in next-history-a and are not repeated here.

## Decisions

1. **New module `src/ffapp/roster_war.py`, not more code in `managers.py`.**
   - `managers.py` is already about 600 lines of Manager-page logic.
   - The new module imports `weekly_war`, `roster_weeks`, `roster_owners` and `bracket_places`, so the two splits can't drift apart.
   - Alternative rejected: a field in each WAR file. The WAR files are committed per season and know nothing of later seasons. Club score needs every season, and a derived export keeps `data/` unchanged.

2. **Started weeks come from the matchup `starters`.**
   - `roster_weeks()` keeps only `players`. A small sibling, `started_weeks()`, reads `starters` the same way (user → week → set).
   - Keeping it separate leaves `roster_weeks()`'s callers untouched.

3. **File shape** (`site/data/<league>/roster-war.json`). Keyed by user id, with names, so pages join to `managers.json` and `config/leagues.yaml` colours:

   ```json
   {
     "league_key": "dynasty",
     "generated_at": "…",
     "seasons": ["2022", "…", "2026"],
     "through_week": {"2026": 11},
     "tiers": {"legend": 6, "icon": 3, "favorite": 1.5},
     "managers": {
       "<uid>": {
         "name": "tg1212",
         "totals": {"2026": {"war": 3.1, "started": 2.4, "by_position": {"RB": 5.4}}, "all": {}},
         "players": [{
           "player_id": "9221",
           "name": "Jahmyr Gibbs",
           "position": "RB",
           "seasons": {"2026": {"war": 2.31, "started": 2.05, "weeks": 11, "starts": 10, "place": null}},
           "war": 6.8,
           "started": 6.1,
           "season_count": 3,
           "placings": {"1": 0, "2": 1, "3": 0},
           "club_score": 10.3,
           "tier": "legend"
         }]
       }
     },
     "players": {
       "9221": {
         "name": "…",
         "position": "RB",
         "seasons": {"2026": {"war": 2.31, "free_agent": 0.0, "rosters": {"<uid>": 2.31}}},
         "titles": [{"season": "2025", "user": "<uid>"}]
       }
     }
   }
   ```

   - Players are sorted by club score, then id. Values are rounded to 2 places for display and 4 for the additivity check.
   - In the per-Player block, a Player-season appears only with a WAR file entry.

4. **The season half point is prorated** (owner, 2026-11-29): 0.5 × the team's meaningful games played with the Player on the matchup roster ÷ the team's meaningful games played that season (3.3.9.6.3).
   - Meaningful games are the regular-season weeks plus the bracket games the shared bracket shows: winners bracket without the 5th place game, toilet bowl without its 3rd and 5th place games. Consolation games are left out.
   - Each team's playoff games come from the stored brackets (round → week via `BracketRules.week_for_round`, as `schedule_strength.season_bracket` does). The roster that week comes from `roster_weeks()`.
   - In a season in progress, the denominator is the games played so far.
   - Each per-season credit also stores `games` and `team_games`, so pages can show the share.

5. **Season-end place comes from the last stored matchup week's roster.**
   - In season, or before the brackets finish, `bracket_places()` returns {}, so no place is set.
   - The 3/2/1 bonus only applies to finished seasons.

6. **Tiers are applied in the build, with per-league cutoffs as constants in `roster_war.py`** (`TIER_CUTOFFS`, keyed by league: dynasty 6/3/1.5, redraft 4/2.5/1.5, owner 2026-11-29; see notes.md). They are documented in Calculations.txt section 31 and copied into each file's `tiers` block so pages never hard-code them. A league key not in the table uses the dynasty set.

   The place bonus is 1.5 / 1.0 / 0.5 × the season share × the started share of the Player's regular-season roster weeks (3.3.9.6.4), after the sensitivity analysis showed final-week pickups collecting the full flat bonus.

7. **The cutoff analysis is a tool, not a test** (`tools/club_tiers_analysis.py`).
   - It reads both leagues' built `roster-war.json`.
   - It prints quantiles of club score, for skill Players only (no DEF or K).
   - For candidate sets (8/4/2, 10/5/2.5, plus a quantile set such as the top 2%, 6% and 15%), it prints the pairs per tier per league and per Manager, and names the Legends.
   - The owner's choice and its reasons are recorded in `notes.md`.

8. **Build wiring.** `export.py` calls `roster_war_export(store, key)` after the WAR export and writes the file only when the league has WAR files. The league index gains `"roster_war": {"file": "<league>/roster-war.json"}`. `stamp-site` needs nothing new, because no new script is referenced.

## Risks / Trade-offs

- **[Weeks with no matchup rosters credit nobody]** (very old weeks, or rows missing `players`). → Those weeks fall into the free-agent share, so additivity still holds. A test covers it, and the doc names it.
- **[A former Manager's roster id passes to a new user mid-history]** → `roster_owners()` resolves per season, as `managers.json` already does.
- **[Build time]** `weekly_war` and `roster_weeks` read every season again, as `trades_export` already does. → Cheap (seconds). Results could be shared later if the build slows.
- **[Cutoffs set on a small sample]** (about 12 Managers × 5 seasons per league) → The analysis shows several candidate sets, and Calculations.txt records the date the cutoffs were chosen so they can be reviewed yearly.

## Migration Plan

Additive only:
- the new file appears on the next build and deploy;
- nothing reads it until next-history-a and next-managers;
- rollback means removing the export call.
