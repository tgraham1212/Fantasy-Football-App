# Design

## Context

See proposal.md for the motivation. What shapes the approach:

- Everything the awards need is already produced by the build, in memory, before the awards would run: the season WAR files (`war.py`), WAR by roster with each Manager's weekly rosters and season-end rosters (`roster_war.py`), replacement levels (`replacement.py`), lineup choices for every season (`views.season_lineup_choices`, used by `league_records.py`), the trades export (`trades.py`), the draft export with each pick's WAR against its slot (`draft.py`) and the moves with WAR per add (`moves.py`).
- Stored matchups hold `players`, `starters` and `players_points` for every season, and `brackets.json` holds the winners bracket with rounds and winners. Bench, IR and taxi groups were backfilled into the week files by week-data.
- The refresh already downloads Sleeper's Player list once a run for injury statuses (`cli.py`, `injuries.py`). It is about 5 MB and is not stored whole.
- `export.py` builds the per-league files in a fixed order and passes earlier exports to later ones (roster WAR to records and draft).
- The owner's numbers from the explore (2026 through Week 12, dynasty): MVP scores 4.39, 3.66 and 3.13; 12th Man leaders at 44.7, 42.4 and 42.3 points.

## Goals / Non-Goals

**Goals:**

- One module that reads existing exports and stored records and returns every award; no new weekly calculation of WAR or points.
- The same code path for a finished season and the season in progress, so a race becomes the award without a second implementation.
- An analysis the owner can open in Excel before the three values marked TBR are settled.

**Non-Goals:**

- Changing any existing calculation, export or requirement.
- Storing Sleeper's whole Player list, or Player photos.
- Per-Player data files for the profile page (next-players-b).

## Decisions

### 1. `awards.py` consumes the build's exports; it does not recompute them

`awards_export(store, config, league_key, *, war, roster_war, trades, draft, managers)` runs late in `export.py`, after the draft export, and takes the dicts already built. Player awards read the WAR files and roster WAR; Manager of the Year reads the trades, draft and managers exports.

Alternative considered: compute from raw records inside the module. Rejected: it would copy the roster and WAR logic and could drift from the pages that show the same numbers.

### 2. One scoring function per award, returning a ranked list

Each award is a function from a season's inputs to a ranked list of `(id, score, detail)`. The winner is the first entry; the race is the first five and the gap. A finished season stores the winner and the next four as runners-up, so History can show a past race.

### 3. Starter pool size from the league's roster positions

Pool size is the count of the position's named slots in `roster_positions` times the number of rosters; flex slots are ignored. Both leagues give 12 quarterbacks, 24 running backs, 24 wide receivers and 12 tight ends today. Kickers and defences get no MVP score but fill All-Fantasy slots where the league starts them.

Population standard deviation is used, as in the explore. If a pool has fewer than 3 Players or zero spread, the position gets no score that season.

### 4. Points above replacement for the 12th Man and the playoff MVPs

Both use the season replacement level per position already in the WAR file (`replacement[pos].level`), so no new baseline is introduced. Playoff weeks use the same season level.

Alternative for playoff MVPs: win probability added. Rejected for now: it is stored for 2026 only, and one rule for every season is simpler to explain. It can be shown beside the award where stored.

### 5. Manager of the Year parts

| Part | Source | Note |
|---|---|---|
| Lineup choices | `season_lineup_choices`, regular season, summed | Points times the season's wins-per-point rate |
| Trades | trades export, each side's assets `by_season` WAR | Season of the trade only, from the trade's week |
| Draft picks | draft export, each pick's first-season WAR on the drafting roster minus the slot's expected WAR | Redraft uses `slot_war`; dynasty the pick value group's first-season mean, scaled to weeks played in the season in progress |
| Pickups | managers export `moves[season].added[]`, limited to that season | The awards recompute the same-season WAR over the weeks the Manager started him (owner, 2026-12-02: a backup held on the bench costs nothing) |

Wins per point: the derivative of the win probability at an even game, `1 / (sd * sqrt(2 * pi))`, with `sd` the season's spread of the difference between two team scores (from the WAR file constants). The analysis prints this beside the alternative slope of a whole game's score difference (the rate divided by the square root of 2), and the owner picks (TBR on 4.15.1).

### 6. Bios: a slim, committed record with a weekly gate

`bios.py` slims the Player list to fantasy positions and eight fields and writes `data/players/bios.json` (one file, sorted keys, so diffs stay small). The refresh calls it with the payload it already has; a `saved_at` date in the file gates the save to once in 7 days. The first save is run by hand in this change so the awards have rookie seasons.

Alternative: a file per season. Rejected: bios are not seasonal, and the rookie season must be set once.

### 7. Rookie season

`rookie_season = season_of_save - years_exp`, written once. For Players in no bio, the draft export's `exp == 0` picks give it. The analysis lists Players with a WAR row in their apparent first season and no rookie season, so gaps are visible before the award list is trusted.

### 8. Output shape

```
awards.json
  league_key, generated_at
  seasons: { "2026": { status: "in_progress" | "final", through_week,
      player: { mvp, rookie, comeback, improved, twelfth_man: [ {id, name, position, score, war, manager, detail} x5 ],
                all_fantasy: { first: [ {slot, id, name, war, manager} ], second: [...] }, all_rookie: [...] },
      playoff: { championship: {status, week, id, name, score, manager} , semi_finals: [ {...}, {...} ] },
      manager_of_the_year: [ {user, total, lineup, trades, draft, pickups, wins, losses} ] } }
  players: { "<id>": [ {season, award, place} ] }      # honours index for profiles
```

The `players` index lists each Player's wins and team places so a profile reads its honours without scanning seasons.

### 9. Documentation

- `Calculations.txt`: a new section for the awards (MVP score, pools, 12th Man, playoff MVPs, Manager of the Year parts and the wins-per-point rate).
- New feature doc `docs/player-awards.md` with `tools/player_awards_diagram.py`, registered in `tests/test_feature_docs.py` for `src/ffapp/awards.py`, `src/ffapp/bios.py`, `tools/awards_analysis.py` and the two test files.
- Existing feature docs: none are affected. `docs/roster-war.md` is not touched because `roster_war.py` does not change; if the pickups share needs a helper there, that doc and its diagram are updated in the same task.

## Risks / Trade-offs

- [Bench groups are on record only from Week 10 of 2026 (checked in task 2.1: `data/games/<league>/2026/week_10.json` to `week_13.json` carry `groups`; no earlier week or season does)] → A week of the latest season with no record keeps today's taxi squads, as the week files do. In earlier seasons every non-starter week counts as a bench week. Each season's entry carries `bench_groups: {weeks, recorded}` so a page can say so.
- [The MVP score can favour a position with a tight pool; a tight end led 2022] → That is the intended behaviour; the WAR sits beside every score, and the analysis lists both rankings for every season.
- [Three values were open (Most Improved measure, losing-side margin, wins-per-point rate)] → Settled by the owner on 2026-12-02 from the analysis CSV: WAR gain, 15.0 points, and the rate from the WAR win probability.
- [Rookie seasons for Players who left the NFL before the first bio save] → Draft fallback, plus the analysis gap list.
- [A new committed file changes weekly] → One sorted file, a few hundred kilobytes; the weekly gate keeps the refresh commits quiet.
- [Draft part double counts with the draft grades shown on History] → Same source figures; the awards only sum them by Manager and season.

## Migration Plan

Additive. The awards file and the bios record are new; nothing reads them until next-players-a. Rollback is removing the export call; no stored record changes shape.

## Open Questions

- Whether the weekly recap gains award-race findings (for example a new MVP leader) is left to a later change.
