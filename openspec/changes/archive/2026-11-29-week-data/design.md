# Design

## Context

- **Game files** are split by `Store.write_games`:
  - the record keys (`GAME_RECORD_KEYS`: league_key, season, week, log, record) go to the committed `data/games/<league>/<season>/week_NN.json`;
  - the forecast, views and baseline go to the derived `data/games-derived/...`, which is restored from the Actions build cache.
- **`update_games`** (`src/ffapp/games.py`) builds `views` for a finished week only when `stored.get("views") is None or force_records`.
  - During the live week, `build_views` stores the live Actual view, source `live`. Its `wpa` covers only the starters locked at that refresh.
  - When the week turns final, the record is written with full `wpa` (`record_wpa`), but the cached views are kept.
- **`games_export`** (`src/ffapp/games_export.py`) writes each team's starters (`lineup`), `key_players` and `not_playing`. Bench Players appear only in the card-state calculation.
- **Sleeper's matchup rows** list every rostered Player in `players`, IR and taxi included, with points in `players_points`. Checked on week 11 of both leagues: every IR and taxi Player is in both.
- **`rosters.json`** (Sleeper `reserve`, `taxi`) is the current roster only. Its git history starts at 2026-11-13 (49 commits).
- **League settings:**
  - dynasty: `reserve_slots` 2, `taxi_slots` 1;
  - redraft: `reserve_slots` 1, `taxi_slots` 0.

## Goals / Non-Goals

**Goals:**
- Week files that give the Week page everything per team: starters with win probability added, plus bench, IR and taxi rows with the week's points.
- A fix that also corrects the current site's Games tab.

**Non-Goals:**
- Week files for earlier seasons.
- Any change to the win probability added formula, to the views' simulation, or to page code.
- Rebuilding IR groups for weeks 1 to 9 of 2026; there is no source for them. Taxi groups for those weeks are worked out from the current taxi squads (decision 3).

## Decisions

### 1. Rebuild views when they are stale, not on every run
**Choice:** in `update_games`, a finished week also rebuilds its views when any stored view's Actual source is `live`.

**Alternatives:**
- Rebuilding every finished week on every run would cost a simulation per game per week, every 15 minutes.
- Clearing the views when the week turns final needs a "just turned final" signal, which the run does not have after a missed refresh. The source check works however late the next run is.

The rebuild uses the existing `build_views` (log path: Actual view copied from the record, which carries full `wpa`). The views then pass 2.9.6.1 with no new calculation.

### 2. Roster groups as a new committed key, `groups`
**Shape:** `groups: {"<roster_id>": {"ir": [player_id, ...], "taxi": [player_id, ...]}}` at the top level of the game file. `"groups"` is added to `GAME_RECORD_KEYS`.

**Writing:**
- Written for the current week (`week == as_of + 1`) on every run from `data.rosters` (`reserve`, `taxi`), and only when it differs, so 2.6.2 (re-runs change nothing) holds.
- A finished week's groups are never rewritten.

**Alternatives:**
- Putting the groups inside `record` would tie them to the record's lifecycle, which starts only at final. The groups have to be caught while the week is current.
- A separate roster-history file per season would need a new data folder, a storage-tier entry and a reader, all for a value the week file already owns.

### 3. The `bench` list in the export
Each exported team gains:
- `bench`: rows shaped like the starter rows (`player_id`, `name`, `position`, `points`, `status`, `kickoff`, `projected`), plus `group` (`bench`, `ir` or `taxi`);
- `ir_known`: true when the week had a roster record.

**Which Players:**
- Finished weeks: the matchup row's `players` minus its `starters`.
- The live and later weeks: the current roster's players minus the Actual view's starters.

**Groups:**
- Group = `ir` if in `groups.ir`, `taxi` if in `groups.taxi`, else `bench`.
- **Weeks with no `groups` record:** taxi comes from the team's current `taxi` list.
  - A current taxi Player who is in that week's matchup `players` for the same roster is `taxi` (2.11.2.2). The league's rules keep a Player on the taxi squad from the day he joins the roster, so his current place holds for each earlier week he was on it.
  - This is worked out at export from records already held. Nothing is written to the committed files, so a reasoned value is never stored as if it had been observed.
  - Everyone else is `bench`, and `ir_known` is false.
- A league with 0 slots for a group never emits it (2.11.3), even if a stale record lists a Player there.
- Rows are sorted by group (bench, IR, taxi), then by points (or Projection) descending, then by position order.

**Status and points** reuse the existing helpers: `game_state_of` for status, `week_points` for points, and `kickoff_of` for later weeks.
- In the live week, a bench Player's points come from the matchup row's `players_points`, which the hot refresh updates.

`not_playing` stays as it is. The current site reads it; the new page can derive the same from `bench`.

### 4. One-time backfill from git history
`tools/backfill_roster_groups.py`:
- For each league and each 2026 week already final with no `groups`, it takes the last commit of `rosters.json` before that week's last kickoff plus 12 hours, from the NFL schedule record.
- It writes `groups` only when such a commit exists, that is, when the file's git history had begun by that time. Commits are made only on change, so the last commit before the cut-off is the roster at that moment. Otherwise the week keeps no record.
- Result (task 2.3): weeks 10 and 11 filled; the history began on 2026-11-13 at 20:44 UTC, before week 10 ended. Weeks 1 to 9 keep no record; their taxi groups come from decision 3 and their IR stays unknown.
- It runs once in this change. The resulting committed files are the record, and the tool stays in `tools/` for its test.

**Alternative:** reconstructing IR moves from transactions. Sleeper's transactions do not record IR or taxi moves.

## Risks / Trade-offs

- **[Groups caught late]** A Player moved to IR after the last run of a week is recorded in his new group for that week. → Runs every 15 minutes in season make the window small, and the group is what the Manager had at the last refresh.
- **[First deploy commits]** The first run after deploy writes `groups` for the current week of both leagues. → Two expected record commits; they are not churn.
- **[Week file size]** About 13 extra rows per team: roughly +25 KB per dynasty week file before gzip. → Acceptable; 2.2.1 still loads one week at a time.
- **[Rebuild cost on the first run]** Every finished week whose views are still live rebuilds once. → In the current data that is only week 11 of each league.

## Migration Plan

1. Deploy the code. The next cold run rebuilds week 11's views and records the current week's groups.
2. Run the backfill tool locally and commit the week 10 and 11 records with the change.
3. Rollback: revert the commit. The extra `groups` key is ignored by older code, and the derived views rebuild as before.
