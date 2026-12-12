# Design

## Context

See proposal.md for the motivation. The mockup the owner chose from is the private artifact "Live Week mockup" (stat lines and the live Projection 2026-12-11; the change highlight and its refresh simulator 2026-12-12). The facts that shape the approach:

- **Sleeper's stats are live.** The cold refresh committed `data/stats/2026/week_14.json` 13 times during the Thursday game of week 14 (01:29 to 04:32 UTC, 2026-12-11). A receiver's line moved from 1 catch for 5 yards to 2 for 14; a defence's sacks and points allowed moved the same way.
- **Stats and points agree once final, and drift during play.** In those 13 commits, stats times the dynasty scoring matched the matchup points for 12 of 12 Players from the final whistle on. In 8 of the 12 in-game commits, 1 to 3 Players differed by up to 2.0 points (one play), level again a refresh or two later.
- **The hot run does not fetch stats.** `hot.sync_current_week` reads the league, rosters and the week's matchups; `refresh_schedule` reads the scoreboard. Stats come only from the cold run (`stats.refresh_season`). The hot run works on a scratch copy of `data/` and never changes the committed folder (5.2.1).
- **Stored stat records keep Sleeper's whole `stats` object** (about 40 keys for a defence, 30 for a receiver), keyed by Player ID, one file per week, every 2026 week stored.
- **Scoring.** 47 scoring keys hold a value other than 0 across the two leagues. Six are yardage bonuses (`bonus_*`, dynasty only). A defence's points allowed is scored by bracket flags (`pts_allow_7_13` = 1), with the raw number in `pts_allow`. Redraft starts a kicker and scores field goal yards and extra points; dynasty starts no kicker.
- **The live Projection's inputs exist.** Each locked starter is a `Starter` with `fixed` (points so far), `projected`, `share` and `credit`; the Forecast's mean for him is `fixed + share * (projected - credit + bias)` (`simulate.py`), where `bias` is his error pool's mean miss. The week file's starter row carries `points`, `projected` and `clock`, and not the share.
- **The page redraws whole.** `week.js` rebuilds the list and the game view with `innerHTML` on every update, keeping the open game, scroll and focus (2.12.4). Nothing survives a redraw unless it is looked up again.
- **Colour.** `--live` (green, hue 145) marks Live things; `--worse-2` (red, hue 25) is the red of the better and worse scale; `--ink-on-light` is the dark text used on light fills.

Feature docs affected: `docs/next-site.md`, `docs/games-page-states.md`, `docs/refresh-modes.md`, `docs/simulation.md`.

## Goals / Non-Goals

**Goals:**
- A visitor sees how each Player's points were scored, live and afterwards.
- Stat lines are as fresh as the scores beside them.
- A visitor already on the page sees which numbers moved.
- One rule decides what a stat line holds, checked against Sleeper's own points.

**Non-Goals:**
- Recomputing a score from the stats: Sleeper's points are shown as they are, and a line may be one play ahead of or behind them for a refresh.
- Any change to the Forecast, to win probability added or to a stored record.
- The classic Games page and the home page's live board.
- Announcing changes to screen readers (a live region for every score change would talk over the page).

## Decisions

1. **One stat line rule, in Python.** A new small module (`src/ffapp/stat_lines.py`) turns a stat record and a league's scoring into an ordered list of `[key, amount]` pairs: keys whose scoring value and amount are both other than 0, without `bonus_*` keys and without Sleeper's precomputed totals. Any `pts_allow_*` bracket key is replaced by one `pts_allow` item holding the raw number, present whenever the league scores a bracket (so 0 allowed shows). The order is one fixed tuple: passing, rushing, receiving, turnovers, kicking, defence. Alternative: build the line in the page from the raw stats; rejected, because the page would need each league's scoring and the bundle would carry 30 to 40 keys a Player instead of about 4.
2. **Rows carry pairs; the page owns the words.** The week file row gets `stats: [["rush_yd", 52], ["rec", 2], ...]`. The page maps each key to a short label ("rush yd", "rec", "rec TD", "pts allowed") with a copy ID per label, and joins them with commas. A key the page does not know is shown by its key, so a new scoring setting never hides a stat. Amounts show as whole numbers, or one decimal when Sleeper gives a fraction (half sacks).
3. **Same rule for live and finished weeks.** `games_export` calls the rule for every starter and bench-group row whose status is in progress or final, reading the week's stored stats once per week. Finished weeks need no new data: every 2026 week's stats are stored.
4. **The agreement check is the completeness test.** `test_final_lines_agree_with_the_points` scores the pairs on a line with the league's settings (the `pts_allow` item through its bracket), adds the record's bonuses, and compares with the row's points to 0.05, on a fixture. A task runs the same check over every stored 2026 week of both leagues and records the count of Players that agree; a real disagreement found there is reported to the owner before the display work starts.
5. **Stats in the hot run, as an optional read.** `run_hot` calls `stats.fetch_week` and `upsert_week` for the current week on its scratch store, after the matchups and before the export. A `StatsError` or `SleeperError` there is caught, noted in the run's notes and the run carries on with the stats copied from `data/` (5.2.5.1). Nothing is committed: the cold run stays the only writer of `data/stats/`. Alternative: move stats to the hot run only; rejected, the committed record must not depend on the hot run.
6. **Live Projection in the export, without the bias.** For a starter row in progress, `live_projected = fixed + share * (projected - credit)`, rounded to 0.01, from the `Starter` the row was built from. The Forecast's own mean adds the error pool's mean miss, which is a model correction and not a Projection, so the two can differ by a few tenths; `docs/simulation.md` and `Calculations.txt` section 12 say so. The owner agreed the label "Proj" (2026-12-12): the value is arithmetic on Sleeper's Projection. The page shows `Proj 19.9` and the change from `projected` with an up or down mark (a triangle with hidden text "up" or "down"), blue or red as better and worse (9.9.4).
7. **Change highlight from data, not from the screen.** `week.js` keeps a small map of the last drawn payload's numbers: `game|player_id -> points` and `game|roster_id -> score`. On a redraw with a newer payload of the same league and week it compares, and marks each changed element by a `data-flash` key with the class `fl-up` or `fl-down`; the map is then replaced. A first draw, a league or week change, and a step between games (same payload) produce no difference, so nothing is highlighted. Alternative: read the old numbers from the DOM before the redraw; rejected, rounding and hidden groups make it fragile.
8. **Highlight in CSS.** One animation of 4 seconds per kind: the points box starts filled with `--live` (up) or `--worse-2` (down) with `--ink-on-light` text and eases back; the stat line and the team scores start in that colour as text and ease back. The first 35% of the time holds the colour. Under `prefers-reduced-motion: reduce` the timing is `steps(1, end)`: the colour holds for the 4 seconds and returns in one step. A redraw inside the 4 seconds (updates come 30 seconds apart at the fastest) starts the new highlights only. Green and red here mean up and down, not better and worse: a Player's points rising is good for one Manager and bad for the other. Both fills and both text colours are classified in `tests/test_colour_contrast.py` at 4.5:1.
9. **Stat line follows its points.** The stat line is highlighted only together with its Player's points and in their colour. A line that changes while the points stand still (feed drift) is redrawn without a highlight; the points catch up on a later refresh and both light then. Alternative: highlight every line change green; rejected, a lost fumble arriving ahead of its points would flash green.
10. **Win bar moves by a second frame.** After a redraw in which a game's win probability changed, the bar is drawn at the old value and set to the new one on the next frame, with a 0.7 second transition on the segment width and the knot's place; no transition under reduced motion.
11. **Live pill.** The scoreboard's middle shows the existing Live mark (the `--live` pill with the pulsing dot of the playing tag) when `liveState(payload).live` holds and any starter row of the game has status in progress. It sits above the win percentage; the state chips (2.12.5) are unchanged.
12. **Layout on phones.** The stat line wraps under the name inside the Player's cell, in the muted size used for the kickoff time; the live Projection and its change stack on two lines under the score at phone widths, as the mockup did, so the score column keeps its 50 px.

## Risks / Trade-offs

- **Feed drift is visible** (a line one play ahead of its points) -> accepted by the owner (2026-12-12); the points are never altered, and decision 9 keeps the highlight honest.
- **One more Sleeper call per hot run** -> the response is the same one the cold run already reads; a failure is survivable by decision 5. The hot run's duration is reported before and after.
- **Bundle size grows** (about 4 pairs for each of roughly 200 rows per league) -> measured in a task against the KV value limit; the current bundle size is recorded first.
- **A stat Sleeper scores that the rule misses** (a renamed key, a new bracket) -> the agreement check over every stored week catches it for past data; the page shows unknown keys by name.
- **Many highlights at once** on a busy refresh -> the owner judged the solid fill right on the mockup; the 4 seconds can be changed in one CSS variable.
- **Layout check time** rises with about 8 new browser tests; the last whole run took 22.1 minutes against a target of 20 -> the run's minutes are reported, with a seventh local shard proposed past 24.

## Migration Plan

Additive fields only. An older week file or bundle without `stats` or `live_projected` draws as today (no stat line, pregame Projection). The page and the data deploy together through the usual stamp; no stored record changes, so rollback is a revert.

## Open Questions

None that change what gets built. For the owner's review of the built page: the short labels of the stat line (decision 2) are listed in `site-copy.txt` and can be reworded there.
