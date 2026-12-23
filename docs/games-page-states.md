# Games Page States

Every game in a week file is in exactly one of 11 states. The exporter works the state out once,
from the managers' real starters and bench and each player's NFL game as the site saw it at the last
refresh, and stores it on the game as `state`. The Week page (`week.html`) reads that state, so no part of
the page guesses what is going on from which numbers happen to exist. The Games page that first drew one
card look per state was retired with the cutover (2026-12-13); its code is kept in `archive/classic-site/`.

- **States:** `src/ffapp/card_states.py` (`card_state()`), used by `src/ffapp/games_export.py`.
- **Looks:** the Week page's games in `site/week-game.js` (see [next-site.md](next-site.md)); it treats the
  three states with every starter done (O1 to O3) as settled.
- **Calculations:** `Calculations.txt`, section 22 (Game card states).
- **Tests:** `tests/test_card_states.py` (every state and transition), `tests/layout/test_next_week.py`
  (the Week page in every state), on the fixture week in `tests/layout/game_states.py`. The bracket fields of
  finished playoff weeks: `tests/test_games_export.py` (`test_final_playoff_week_keeps_its_bracket`,
  `test_final_first_playoff_week_lists_the_byes`).

## Diagram

![Game card states and transitions](images/games-states/diagram.svg)

Solid arrows are real transitions, numbered as in the table below. Dashed orange arrows only happen because
the site sees the world at each refresh rather than continuously. Any state can also jump forward to a
later one when several changes happen between two refreshes.

## States

A state describes both fantasy teams together, using the managers' real starters and bench, never the Model
lineup.

| Doc | Code | Group | True when | Looks like |
|---|---|---|---|---|
| F1 | `projected` | Pre game | A later playoff week whose pairing is still a forecast | Forecast, key players, round label with how often the pairing happened |
| F2 | `scheduled` | Pre game | A later regular-season week | Forecast, key players, kickoff times |
| C | `not_started` | Pre game | The current week; nobody on either roster has kicked off | As F2: no Model / Actual toggle |
| L1 | `scoring` | Live | A starter is in a game in progress | LIVE badge, points so far, full lineups |
| L2 | `bench_only` | Live | No starter playing, a bench player is, starters still to play | Bench playing chip, no badge, full lineups |
| P1 | `paused` | Paused | Nobody playing; some starters played, some still to play | Points so far, full lineups |
| P2 | `paused_no_points` | Paused | Nobody playing; no starter has played, a bench player has | Forecast, key players, toggle |
| O1 | `starters_done` | Games over | Every starter finished; bench still to play, nobody playing | Unofficial and Bench to play chips, winner check, key players by impact |
| O2 | `starters_done_bench_playing` | Games over | Every starter finished; a bench player playing | Unofficial and Bench playing chips, winner check, key players by impact |
| O3 | `all_done` | Games over | Every player finished; Sleeper has not scored the week | Unofficial chip, winner check, key players by impact |
| PW | `final` | Past | Sleeper has scored the week | Winner check, key players by impact |

Key players by impact (O1 to PW, Actual view): the four starters with the largest win probability added in
either direction, largest first; ties on the whole percentage shown go QB, RB, WR, TE, DEF, K. The Model view
of these states shows the full lineup, because win probability added exists only for the managers' real
starters.

## Real Transitions

| # | From → to | Trigger |
|---|---|---|
| 1 | F2 → C | Sleeper scores the week before, so this week becomes current |
| 2 | F1 → C | The previous round is scored: the pairing is settled as the week becomes current |
| 3 | C → L1 | A starter kicks off |
| 4 | C → L2 | Only a bench player kicks off |
| 5 | L1 → L2 | The playing starters' games end while a bench player plays on; starters still to play |
| 6 | L2 → L1 | A starter kicks off |
| 7 | L1 → P1 | Every game in progress ends; starters still to play |
| 8 | P1 → L1 | A starter kicks off |
| 9 | L2 → P2 | The bench game ends; no starter has played yet |
| 10 | P2 → L2 | A bench player kicks off |
| 11 | L2 → P1 | The bench game ends; some starters had already played |
| 12 | P1 → L2 | Only a bench player kicks off |
| 13 | P2 → L1 | A starter kicks off |
| 14 | L1 → O1 | The last starter's game ends; bench still to play, none playing |
| 15 | L1 → O2 | The last starter's game ends while a bench player is playing |
| 16 | L1 → O3 | The last starter and the last bench player finish together (often Monday night) |
| 17 | P1 → O1 | The remaining starters' games are cancelled (finished with 0) |
| 18 | O1 → O2 | A bench player kicks off |
| 19 | O2 → O1 | The bench game ends; more bench still to play |
| 20 | O2 → O3 | The last bench player's game ends |
| 21 | O3 → PW | Sleeper scores the week |

## Snapshot-Only Transitions

| # | From → to | Why it can happen |
|---|---|---|
| A | C → P1 | A starter's whole game is played between two refreshes (Thursday night: the run after the game is the first to see it) |
| B | C → P2 | The same, for a bench player's game |
| any | any → later | Several real transitions happen between refreshes, so the page skips the states in between |

## Rules

- **Real lineups decide.** States use the managers' actual starters and bench, so switching between the Model
  and Actual views never changes a card's state.
- **No game means finished.** A player on bye, or an empty starter slot, can never score, so he counts as
  finished from the start of the week. A player ruled out counts as finished only when his team's game is over.
- **A ruled-out player reads "Out".** When Sleeper withdraws a player's points total (Calc 2), his starter and
  bench rows in the week file carry `out`, and until his kickoff the row shows "Out" in place of a projection.
  The mark changes no card's state.
- **Postponed and cancelled games.** A postponed game keeps its players unfinished until it is played; a
  cancelled one finishes them with 0 points (ESPN reports it as over).
- **A week is past only when Sleeper scores it.** Until then a finished game is unofficial (O1 to O3), though it
  already shows the winner check for the team ahead.
- **Snapshots, not a feed.** The page shows the state of its latest refresh; the dashed transitions exist only
  because of that.

## Bench, IR and Taxi Rows

Besides its starters, each team in a week file carries a `bench` list for the Week page. Each row covers
one rostered non-starter: Player, position, `group`
(`bench`, `ir` or `taxi`), Projection, points, game status and kickoff. Which fields are filled depends
on the week:

- **Finished week:** Sleeper's points, status `final`.
- **Current week:** the Player's NFL game state; points once his game is under way; his kickoff while it
  is scheduled.
- **Later week:** his kickoff and Projection only.

Groups come from the week's own record (`groups` in `data/games/`, kept from the last run while the week
was current), so a Player activated after the week keeps his IR group for it. Weeks 10 and 11 of 2026 were
filled once from the git history of `rosters.json` (`tools/backfill_roster_groups.py`). Earlier weeks have
no record:
- their IR is unknown (`ir_known` is false), and those Players show in the bench group;
- their taxi group is today's taxi squad, kept to the Players who were on that roster that week. A Player
  stays on the taxi squad from the day he joins the roster.

A group the league's roster settings do not allow is never listed, so the redraft league has no taxi
group (`week_groups()` in `src/ffapp/games_export.py`).

## Stat Lines and the Live Projection

Two more fields serve the Week page.

- **`stats`** on a starter, bench or taxi row whose game is in progress or final, in the current week and
  in finished weeks: a list of `[stat, amount]` pairs from the week's stored stats
  (`data/stats/<season>/week_NN.json`), built by `stat_line()` in `src/ffapp/stat_lines.py`. It holds only
  the stats the league scores, only non-zero amounts, no bonuses, in one fixed order. For a defence the
  points-allowed brackets become one `pts_allow` item with the real number, 0 included. A row without
  stats has no `stats` field.
- **`live_projected`** on a starter row whose game is in progress: his points so far plus his pregame
  Projection for the share of his game left, less a defence's credit (Calc 12). Rows before kickoff and
  rows that are final have no such field.

`tests/test_stat_lines.py` checks on sample lines that a line times the league's scoring, plus the
bonuses, equals the Player's points within 0.05. The same check ran once over weeks 1 to 13 of 2026 from
the stored records (2026-12-11): 4,254 of 4,259 Player-weeks agreed. In the other five the stored stats
and Sleeper's matchup points disagree, and seven more Player-weeks have points and no stat record, so
the page shows Sleeper's points untouched and the line as stored.

## The Scoreboard in the Current Week

The current week's file also carries `nfl`: the NFL scoreboard it was built with, with each game's
`away`, `home`, `kickoff_utc` and `state`, and `fetched_at`, the time the scoreboard was read (`scoreboard()`
in `src/ffapp/games_export.py`). Finished and later weeks have none. The site marks a week Live from it
([next-site.md](next-site.md)).

## Kickoff Ranges and the Bench Clock in the Live Week

While a week is live, each game of its file also carries `kickoff_hist`: the score ranges of the pre-kickoff
baseline (`live_baseline()` in `src/ffapp/games.py`, the same provisional Forecast that win probability added
is measured from), in the order of the game's teams. A bench row of a Player whose game is in progress carries
`clock`, the quarter and clock, as starter rows do. The Week page
draws the kickoff ranges once both starting lineups are finished and shows the clock on bench and taxi rows
([next-site.md](next-site.md)).

## Bracket Fields in Finished Playoff Weeks

A playoff game keeps its bracket key (`winners-r1-m1`) from the live week to the finished week, so a link to
it keeps opening it. A finished week is built from the stored record, which keeps only a pair key (`5-6`) and
the bracket name. Each finished playoff week's games therefore get their key, `round`, `match`, `place` and
`seeds` from `played_bracket()` in `src/ffapp/bracket.py` when the file is written (`bracket_fields()` in
`src/ffapp/games_export.py`; Calculations section 8). Each game is matched to Sleeper's bracket by round and its
two roster IDs, never by Sleeper's winner, which can lag a day. The seeds follow the game's own team order.
The finished first playoff week also lists the byes, seeds 1 and 2 of each bracket the week carries: the
championship bracket, plus the toilet bowl in a toilet-bowl league. The Season page's final bracket uses the
same function, so the two pages show the same seeds. A game with no match in Sleeper's bracket keeps its pair
key and has no seeds, and the build logs a warning (week-files 2.2.4 and 2.2.4.1).

## Gallery

Each image is the state's card from the fixture week (a real finished week edited per state), as the
retired Games page drew it before the cutover (2026-12-13). Redraw them
after any change to how cards look:

```
python -X utf8 tools/games_states_gallery.py
```

### F1 · Future, Projected
![F1 future, projected](images/games-states/F1-projected.png)

### F2 · Future, Scheduled
![F2 future, scheduled](images/games-states/F2-scheduled.png)

### C · Current Week, Not Started
![C current week, not started](images/games-states/C-not-started.png)

### L1 · Points Being Scored
![L1 points being scored](images/games-states/L1-scoring.png)

### L2 · No Points Being Scored
![L2 no points being scored](images/games-states/L2-bench-only.png)

### P1 · Paused, Scoring Started
![P1 paused, scoring started](images/games-states/P1-paused.png)

### P2 · Paused, No Points Yet
![P2 paused, no points yet](images/games-states/P2-paused-no-points.png)

### O1 · Starters Done, Bench to Play
![O1 starters done, bench to play](images/games-states/O1-starters-done.png)

### O2 · Starters Done, Bench Playing
![O2 starters done, bench playing](images/games-states/O2-starters-done-bench-playing.png)

### O3 · All Players Done, Unofficial
![O3 all players done, unofficial](images/games-states/O3-all-done.png)

### PW · Past Week
![PW past week, Actual view](images/games-states/PW-final.png)

Past week, Model view (full lineup):

![PW past week, Model view](images/games-states/PW-final-model.png)

## Keeping This Document Current

- Change this document, the diagram and `Calculations.txt` section 22 together whenever a state, a
  transition or a game's look changes (`src/ffapp/card_states.py`, `src/ffapp/games_export.py`,
  `site/week-game.js`).
- Redraw the gallery with `python -X utf8 tools/games_states_gallery.py` after any change to how game
  cards look.
- The diagram above was drawn by hand before the feature-docs standard. Give it a generator
  script under `tools/` the next time it changes.
