# Design

## Context

A week file is written by `games_export()` (`src/ffapp/games_export.py`) from the week's stored game file in
`data/games/<league>/<season>/`. A week still to be played uses the stored `forecast` block. Its playoff games
come from `playoff_games()` (`src/ffapp/forecast.py`) with a bracket key (`winners-r2-m3`), round, match, place,
seeds and, in round 1, byes. A finished week uses the stored `record` block, built by `record_from_log()` or
`record_from_pre_week()` (`src/ffapp/games.py`). These keep only the bracket name, a pair key (`5-6`), the
teams, scores and winner. The export copies whichever block it has, so round, match, place and seeds are
`null` and byes are `[]` from the moment a playoff week is final (seen 2026-12-22 for week 15 in both
leagues).

Everything needed to put them back is already stored:

- **Sleeper's brackets** (`data/leagues/<league>/<season>/brackets.json`, read as `SeasonData.winners_bracket` and
  `losers_bracket`): each game's round `r`, match `m`, place `p` and teams `t1`, `t2`. The winner `w` can lag a
  day behind the scores (on 2026-12-22 week 15 was final but `w` was still empty), so nothing here may depend
  on it.
- **The final regular-season seed order:** `seed_order(regular_season_records(...))` (`src/ffapp/standings.py`).
  Within each bracket a seed is the team's place in `BracketRules.winners_seeds()` or `losers_seeds()`, as the
  Forecast numbers them. Verified 2026-12-22: both leagues' round 1 is seeds 4 v 5 (match 1) and 6 v 3
  (match 2), in both brackets.
- `season_bracket()` (`src/ffapp/schedule_strength.py`) already builds this for a finished season's Season page
  bracket (4.10.5), with the same keys and seeds. It is the pattern to follow.

## Goals / Non-Goals

**Goals:**
- A finished playoff week's file carries the same bracket fields as the live week's file, for every bracket
  game the record holds, in both leagues.
- One function works out the played bracket's keys, seeds and byes for the Week page and the Season page.

**Non-Goals:**
- Changing the stored game records or rebuilding any season's records.
- The projected bracket for unpaired weeks (2.3.3) and the page code that draws brackets.
- Consolation games outside the league's brackets. A record holds only games found in Sleeper's brackets
  (`week_games()`), so there are none to label.

## Decisions

### 1. Add the bracket fields when the week file is written, not to the stored record

In `games_export()`, for a final week at or after `playoff_week_start`, each game in the record is matched to
its Sleeper bracket game by round and the pair of roster IDs. It takes that game's bracket key, round, match,
place and seeds, with the seeds in the game's own team order. The first playoff week also gets the two byes of
each bracket.

*Alternative:* write the fields into the record in `record_from_log()` and `record_from_pre_week()`. Rejected:
records are written once and kept, so every finished playoff week of every season would need a forced rebuild
of committed records (`force_records`), which reruns the lineup views and win probability added for those
weeks. Adding the fields at export is a pure function of stored data, it is cheap, and it fixes every week the
next time the site is built.

### 2. The exported key becomes the bracket key; the record keeps its pair key

The week file's `key` for a matched game is the bracket key (`winners-r1-m1`), the key the game had while the
week was live. Links stay the same from live to final, and the Season page's bracket links (which already use
bracket keys) open the game. Inside the build, nothing changes: lineup views are still looked up by pair
(`games_export.py` already computes `pair` separately), and the record keeps its pair key.

*Alternative:* keep the pair key in the file and add only the other fields. Rejected: the Season page bracket
links and links copied during the live week would still fail (2.12.6.1.1).

### 3. One played-bracket function in `bracket.py`, taking the seed order as an argument

`played_bracket(rules, winners_entries, losers_entries, seed_order)` returns each bracket game, keyed by round
and roster pair, with its key, round, match, place and a seed for each roster ID, plus the round-1 byes of each
bracket. It returns both brackets, as `season_bracket()` uses them; the week file takes byes only for the
brackets its weeks carry (the championship bracket, plus the toilet bowl in a toilet-bowl league), the same
brackets `week_games()` and the Forecast's `playoff_games()` include, so the dynasty league's Week page shows
no bye-only consolation bracket. It takes the seed order rather than reading standings itself, because `odds.py` imports `bracket.py` and the
regular-season helpers live in `odds.py` and `standings.py`. `season_bracket()` and `games_export()` both
call it, so the Season page and the Week page cannot show different seeds.

*Alternative:* a second copy of the seeding logic in `games_export.py`. Rejected: two copies of the seeding
can drift apart, and Calculations section 8 should name one place.

### 4. Unmatched games stay as they are

A record game with no matching Sleeper bracket game (not expected, since records hold only bracket games) is
written as it is now, with its pair key and no seeds. The export logs a warning rather than failing the build.

### Feature docs affected

- `docs/games-page-states.md`: `games_export.py` is registered to it. A note on the bracket fields of finished
  playoff weeks (no diagram, as now).
- `docs/strength-of-schedule.md`: `schedule_strength.py` is registered to it. The final playoff bracket step
  names the shared function; its diagram is redrawn (`tools/strength_of_schedule_diagram.py`).
- `Calculations.txt` section 8 (Playoff bracket, code `bracket.py`): the real bracket for played rounds, its
  seeds and byes.
- Not affected: `docs/next-site.md` and `docs/recap.md` (no page or recap code changes).

## Risks / Trade-offs

- [Sleeper's bracket lags the scores, or changes a pairing after a week is final] → matching uses round and
  the two roster IDs from the record, never `w` or `l`. A pair Sleeper no longer lists falls back to Decision 4.
- [The regular-season seed order differs from Sleeper's on a tie the app breaks differently] → the same order
  already seeds the Season page bracket and the Forecast. The round-1 check (seeds 4 v 5 and 3 v 6 in each
  bracket game Sleeper paired) is part of the tests, so a disagreement fails the build's tests rather than
  showing wrong seeds.
- [The key change breaks something that looked up a finished playoff game by its pair key] → checked
  2026-12-22: the club page links by week, Python code reads pair keys only from records, and the recap reads
  the exported files. The tests cover the recap's champion finding on an exported final week.

## Migration Plan

No data migration. The next cold run after the push rebuilds the week files, and finished playoff weeks get
their seeds, byes and bracket keys back. To undo, revert the commit; the following cold run writes the old
files.
