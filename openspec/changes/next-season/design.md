# Design

## Context

`site/next/season.html` is a placeholder. Everything the board needs is already in the site data except past brackets (see proposal.md, Why):

| Section | Source |
|---|---|
| Record, For, Against, Form, week by week, Next 3, Strength of Schedule | `schedule.json` → `seasons[year].ranks[]` (one row per Manager; `cells[]` per week with `opp`, `opp_rank`, `points`, `upcoming`; `played`, `upcoming`, `season` averages; `record`) |
| ELO and weekly change | league export `ratings.managers[user].mu`, indexed by `ratings.weeks` (every season, every week) |
| Playoffs, Bye, Semis, Final, Title, bottom column, seed shares | league export `teams[]` (current season only) |
| Preseason Grade and the preseason Playoff Forecast | `preseason.json` → `seasons[year].teams[]` (every season) |
| Final places, champion, season records | `managers.json` → `history.finishes`; `records.json` → `champions`, `weekly`, `season`, `players` |
| Current playoff bracket | the playoff week files, as on the Week page (`week-bracket.js`) |
| Past playoff brackets | **new**: `schedule.json` → `seasons[year].playoffs` (4.10.5) |

Two facts found while drawing PH-Season:
- A `schedule.json` cell's `points` are the **opponent's** points that week (it is a strength of schedule table). A Manager's own points are read from the opponent's row: the cell in `ranks[opp].cells` for the same week.
- The "before" dot of Preseason to now is the Playoff Forecast in `preseason.json`, the Forecast behind the grade. For zagaplooza that is 15%, as the board says. The league export's `history` week 0 (72% for zagaplooza) is the first in-season run, not the preseason Forecast.

## Goals / Non-Goals

**Goals:**
- Season draws every stored season from files the site already loads, plus the one bracket block.
- The movement chart, bracket and colour scales are the shared ones (`movement.js`, `week-bracket.js`, `tokens.css`). No second implementation.
- The page files stay small (under about 400 lines each), so later changes can read them cheaply.

**Non-Goals:**
- No `/next/` Draft, Preseason or Strength of Schedule detail pages. The cards and the link open the current site (owner 2026-11-29).
- No new calculation. Every figure already exists in an export.
- No weekly Forecasts for 2022 to 2025. Those sections stay hidden (1.6.13).
- No change to the old site.

## Decisions

1. **One state function decides the layout.** `seasonState(year, data)` returns one of the following, and every section reads it:

   | State | Condition |
   |---|---|
   | `predraft` | the newest season has no preseason Forecast and no played week. The page shows the previous season `complete`, with the Draft card first |
   | `preseason` | preseason Forecast present, no week played, week 1 not under way |
   | `regular` | some regular weeks played |
   | `locked` | all regular weeks final, no playoff week under way |
   | `playoffs` | a playoff week under way or final, and the final not played |
   | `complete` | the final played (a champion recorded) |

   For a past season (`year` ≠ the league export's season), the state is always `complete`, with `forecasts: false`. This mirrors Home's `stateOf` and makes each state one fixture in the layout tests. The alternative, checks spread across the sections, is what made Week's states hard to test.

2. **Standings order.**
   - `complete`: final place (from `managers.json` finishes).
   - Otherwise: win value (ties count half), then points for, the simulation's own order (1.1.7), so the table and the Forecast agree.
   - `preseason`: preseason grade order, then the preseason Playoff Forecast.

3. **Own points from the opponent's cell.** A small helper, `weekTable(seasonEntry)`, builds `{user → week → {pts, opp, oppPts, result, rank, upcoming, oppRank}}` once. Standings (For, Against, Form), week by week and Next 3 all read it. Weekly rank is computed among the week's scores, as `schedule_strength.weekly_ranks` does. The heat bands are the Week recap season table's own (`heatStep` from `week-recap.js`), so the two tables shade a week alike.

4. **Movement chart reuse.** Preseason to now calls `movementChart(rows, ctx, {id, title, extra})`, with the grade pill as the `extra` column and rows sorted by `after − before`. In `preseason`, every `after` is null, so the chart draws dots only (already supported). The biggest-climb sentence is a template in `season-text.js`, shown when the climb is at least 10 points (1.6.3.1).

5. **Past brackets in `schedule.json`.** `schedule_strength.season_bracket(data, owners)` reads the stored `winners_bracket`, `losers_bracket` and the playoff weeks' matchups. It writes:
   ```
   playoffs: { toilet_bowl, weeks: [ { week, byes: [{bracket, seed, roster_id, display_name}],
                games: [{key, bracket, round, match, place, seeds, teams: [{roster_id, user, display_name, actual}], winner}] } ] }
   ```
   This is the subset of a playoff week file that `renderBracket` reads, so the same function draws past and current brackets.
   - **Seeds:** the regular-season final order, as Sleeper seeds them.
   - **Places:** Sleeper's `p` field.
   - **Kinds:** each game keeps the bracket it came from (winners or losers); placement games keep Sleeper's `p`. `league_records.bracket_kinds` turned out not to be needed.

   The block is written only when the final has a winner (4.10.5). `schedule.json` is the right home because it is already per season and already loaded by Season. A new file would add a fetch for one block.

6. **`renderBracket` without links.** Past seasons have no week files, so their games cannot open the Week page. `ctx.hrefFor` may return null, and `gameHtml` then draws a `<div class="bracket-game">` in place of the link. The Week page passes a function as today and is unchanged.

7. **Season summary in `complete`.** The champion card comes from `records.json` champions for the season: Manager, Team Name, record, points and best Player. Then the final bracket, then "Records this season": the entries in `records.json` (`weekly`, `season`, `players`) whose `season` is the shown year and whose rank is 1, tagged gold, most recent category order kept. If none, the list is left out.

8. **Phone S2 is CSS plus one disclosure.** One markup serves both widths:
   - **Standings:** each row has a `<button aria-expanded>` on the Manager cell. Below 700 px the For, Against, ELO, Grade, Next 3, Bye and Title cells move into a detail block under the row (`display: none` until expanded). At 700 px and wider the button is inert styling and every column shows.
   - **Heat tables** (seed table, week by week): the cells are plain shading, with numbers printed at 700 px and wider. Below 700 px the numbers hide, and each row's Manager name becomes a 48 px `<button aria-expanded>` that opens a detail row under it listing that Manager's numbers ("Week 3: 182.1, won v khar432", "Seed 1: 95%"). The first build made each cell a focusable button with a read-out line. The touch check failed it, because the cells are 9 to 13 px wide, so the owner chose the row as the tap target (2026-11-29).

   Alternatives considered: a separate phone render (two code paths to test), a tooltip popover (hover does not exist on phones and covers neighbours), tiny always-printed numbers (below the type scale) and sideways scrolling for the two tables (S1).

9. **Files.**
   - `season.js`: load, state, header, switch, live redraw, summary.
   - `season-tables.js`: standings, seed table, week by week, Strength of Schedule.
   - `season-text.js`: copy NX-296 on.
   - `season.css`: a 12-column grid at 1000 px and up (Preseason to now and Strength of Schedule span 6 each), one column below 700 px. Token colours only. Probabilities use the `--prob-1` to `--prob-5` steps; the heat bands use the tokens of the Week recap season table.

10. **Season switch.** Links `season.html?league=…&season=YYYY`, one per stored season (`schedule.json` seasons). The current season has no `season=` parameter, so links from other tabs stay short. On phones the same links sit in a horizontal segmented row that wraps. Six seasons fit in two rows at 360 px, each link at least 48 px tall.

11. **Live updates.** Season draws through `onShell` from `shell.js`, as Home does, so a newer bundle calls it again. It redraws from the new league export and keeps `scrollY`, the chosen season and the opened row ids.

## Risks / Trade-offs

- **[Risk] The bracket seeds for re-seeded seasons** (dynasty `playoff_seed_type` 1) come from the final regular-season order, and a tiebreak that differs from Sleeper's would swap two seeds. → The test compares the 2022–2025 seeds against Sleeper's first-round pairings: seed 3 v 6 and 4 v 5 in round 1. Any mismatch fails the build test.
- **[Risk] The weekly rank ties** (two equal scores) differ from the Week recap's table. → Both use `1 + count(higher)`, the export's rule.
- **[Trade-off] Phone heat cells drop their numbers.** Exact values take a tap. The owner accepted this with S2.
- **[Risk] The predraft detection** depends on Sleeper creating the new season before the draft. → If the new season does not exist yet, the newest stored season is `complete` and simply shows its summary, which is the same page.
- **[Risk] Past ELO change** reads the previous rating week. The first week of a season would compare against last season's end. → The change shown for a completed season is its final week's change, never week 1's.

## Migration Plan

- Additive. `schedule.json` gains a key that the old site ignores. Deploy as usual (stamp, CI, deploy).
- Rollback: revert the commit. The placeholder returns and the extra key is unread.

## Changes After the First Build (Owner, 2026-11-29)

12. **Seed table columns.**
    - No bottom column: seeds 11 and 12 already show it.
    - In a toilet-bowl league, a TB Title column comes first, from the new `losers_title` share (1.1.9.5). `simulate.summarize` counts `result.losers_winner`, which the runs already compute.
    - The share appears in the stored Forecasts from the next cold run, and the column stays empty until then.
13. **Orders.** Preseason to now passes the rows in standings order (`movementChart` `order: "given"`). Final Standings keep the regular-season order, with the finishes marked from `managers.json`:
    - place 1: gold;
    - place 2: silver;
    - place 3: bronze;
    - last place in a toilet-bowl league: the toilet bowl winner.
14. **Brackets (shared `week-bracket.js`, so the Week page too).**
    - Meaningful games only: no 5th place game in the championship bracket, and no 3rd or 5th place game in the toilet bowl. The consolation bracket keeps all of its games.
    - First round: seed 1's bye on top, seed 2's at the bottom.
    - The 3rd place winner is marked in bronze.
    - The toilet bowl final's lower scorer is marked as the toilet bowl winner. That is the same team `managers.py` places last.
15. **Season records.** `records.json` gains `season_bests` (4.8.7): per season, the best entry in each weekly record and the Player best game, overall and at each position the lineup starts, marked `league_record` when it is rank 1 all time. The summary lists them under any league records, gold or silver tagged.
