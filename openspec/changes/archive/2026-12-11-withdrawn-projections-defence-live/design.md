# Design

## Context

See proposal.md for the motivation and the measurements. The facts that shape the approach:

- `projections.upsert_week` drops a row without a points total and keeps a stored Player who is absent from the incoming rows, so a withdrawn total is never seen.
- `scoring.record_points(record, scoring)` is the function that turns a stored Projection into league points; `src/ffapp` reads Projections in 48 places, most through it.
- The live score of a locked starter is `fixed + share * (projected + bias) + sqrt(share) * (residual - bias)` (`simulate.py`), and live win probability added uses `points + share * projected` (`games.live_wpa`). Both take a `Starter` built in `live.live_lineup`.
- The stored NFL schedule already holds each game's `home_score` and `away_score` during a game.
- The refresh requests every regular-season week of the current season each time, so weeks 10 to 14 of 2026 pass through the new rule on the first refresh after the change.
- The forecast log (2.4.2) freezes each starter's projection at kickoff; for weeks 10 to 13 it holds the old totals.

## Goals / Non-Goals

**Goals:**
- A ruled-out Player counts as 0 and reads "Out" before his kickoff.
- A defence's kickoff adds nothing to its win probability added or its team's live Forecast.
- The correction of 2026 weeks 10 to 14 is measured before it is committed.

**Non-Goals:**
- Weeks before 2026 week 10 and earlier seasons: no evidence exists.
- The other items on the owner's live Week list (shading, tags, tug of war bars, stat lines): a later change.
- Sleeper's own live Projections: still not used (owner's earlier decision, Calc 12).
- The noise pools and calibration: checked for effect (task 5.4), not changed here.

## Decisions

1. **Mark, do not delete.** A withdrawn record keeps its stat line and gains `withdrawn_at` (the refresh time, UTC). Alternative: overwrite the total with 0; rejected, because the last total is the evidence if the mark turns out wrong (rule 6.3.6.3) and is worth showing later.
2. **Zero at one point.** `record_points` returns 0 for a marked record, so lineups, Forecasts, the log, replacement picks and the pages follow without their own rule. Every reader of a Projection's `stats` that bypasses `record_points` is listed and routed through it or given the same check (task 1.4). Alternative: a check at each use; rejected as easy to miss.
3. **Two ways the mark clears.** A row with a total clears it in `upsert_week` whether or not the values changed (6.3.6.2). The stats refresh clears it for a Player with a game played that week (6.3.6.3), so the 18 measured cases restore themselves. Until a week's stats exist the mark stands.
4. **The record reads the mark, not the log.** `record_from_log` counts a starter as 0 when his stored Projection is marked (2.5.4). Alternative: rewrite the committed log entries for weeks 10 to 13; rejected, the log is a record of what the site said.
5. **Defence credit from the league's settings.** A new function in `scoring.py` returns the points-allowed credit for an opponent score from the league's seven `pts_allow_*` values (0, 1 to 6, 7 to 13, 14 to 20, 21 to 27, 28 to 34, 35 or more), with a missing value counting as 0; nothing is hardcoded (owner, 2026-12-11). `Starter` gains `credit` (default 0), set in `live_lineup` for a defence in progress from the opponent's score in the stored schedule. The live formula becomes `fixed + share * (projected - credit + bias) + sqrt(share) * (residual - bias)`, and live win probability added uses `points + share * (projected - credit)`. At kickoff this is the Projection; at the final whistle it is the actual score; a final defence is unchanged. Alternative: remove the credit from `fixed` and score points allowed apart; rejected, it needs a split of the Projection that Sleeper does not give per bracket in a usable form.
6. **Opponent's score from the scoreboard.** The credit uses the opponent's scoreboard score. Sleeper's points allowed can differ by a few points in a game (for example points scored against the offence), which moves the credit by one bracket at most for part of a game; the formula still ends at the actual score.
7. **"Out" from the week file.** Starter and bench rows gain `out: true` (2.11.4). Both pages show "Out" where the Projection stands, for a row with the mark and no kickoff yet. After kickoff the row follows today's rules (points, final).
8. **History in the same change, measured first.** After the code is in, one refresh marks weeks 10 to 14, the stats rule clears the Players who played, and the records for weeks 10 to 13 and the 2026 replacement levels are rebuilt. A scratch analysis compares before and after (each game's win probability, each starter's win probability added, each position's replacement value, the largest WAR moves) and the owner sees it before the data is committed.
9. **Feature docs affected:** `docs/simulation.md` (`games.py`, `live.py`, `simulate.py`), `docs/games-page-states.md` (`games_export.py`, `site/games.js`), and the doc registered for `site/next/week-game.js`; each is updated and its diagram redrawn. `Calculations.txt` sections 2, 12 and 13 change.

## Risks / Trade-offs

- [Sleeper withdraws a total for a reason other than a ruling out] → 95% of measured cases did not play; the 5% restore when stats arrive (6.3.6.3); the last total is kept.
- [A Player ruled out after the last refresh before kickoff] → as today, the log holds his last projection; the mark arrives at the next refresh and the record counts him as 0 (2.5.4).
- [Replacement levels and WAR for 2026 shift] → expected to be small (26 of about 300 picks in five weeks); measured and shown to the owner before commit (decision 8).
- [The refresh commits `data/` every 15 minutes in season] → the correction is run locally on a fresh fetch and pushed after a rebase, as other data changes are.
- [Sleeper stops showing withdrawals for old weeks] → marks already stored stay; nothing depends on Sleeper repeating them.

## Migration Plan

1. Land the code with tests.
2. Run the refresh locally; confirm marks on weeks 10 to 14 and none earlier.
3. Rebuild the records for weeks 10 to 13 and the 2026 replacement levels; produce the before and after comparison.
4. Owner reviews the comparison; then commit code and data together.
5. Rollback: revert the commit; the marks are an added field, and the rebuilt files return with the revert.
