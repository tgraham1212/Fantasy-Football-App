# Design

## Context

- **The shell** (`next-foundation`): `shell.js` loads the index, the league export and the games index, draws the header, the timeline and the phone tab bar, and calls each page's `onShell` callback on load and on every update (deployed data or a live bundle). `index.html` is a placeholder with `#timeline` and `#main`.
- **Live today:** `timeline.js` marks a chip Live when a game card in the current week file is in `LIVE_STATES` (`scoring`, `bench_only`), so only rostered Players count. `week.js` uses the same test for its badge. `site/updates.js` already reads ESPN states from the live bundle's `games` map (`state.live`) to pick its check interval.
- **ESPN scoreboard:** `src/ffapp/schedule.py` stores `data/nfl/<season>/week_NN.json` (`fetched_at`, `games[{home, away, kickoff_utc, state, quarter, clock}]`) on every cold and hot run. It doesn't reach `site/data` today except as Player statuses inside the week files.
- **Forecasts:** `odds.simulate_as_of()` builds each stored Forecast from one `SimResult`. Its `weekly_scores[week]` holds every run's simulated score per team, `seeds` every run's final seed, and `inputs.schedule[week]` the pairings. The league export copies each stored team row (`**team`) and adds `change` (live: against the frozen start of the week; otherwise against the previous week).
- **Recaps:** `recaps/week_NN.json` holds `lead`, `stories`, `findings`, `awards`, `records_held`, `season_best_players` (per position, `ALL` included, positions already limited to the league's lineup slots) and `season_table`. `recap-text.js` turns them into text.
- **Records:** `records.json` holds the all-time top 25 lists (`weekly.high_team`, `players.best_games[ALL|QB|…]`), current season included up to the last export.
- **Reusable pieces:** `week-recap.js` has the movement chart (`movementHtml`, private), `week-bracket.js` the brackets, `week-util.js` `biggestSwing`, `teamColour`, `fmt`, `escapeHtml`.

## Goals / Non-Goals

**Goals:**
- Home in small modules (each under about 300 lines): `home.js` (load, state, layout), `home-watch.js` (record rules, no DOM), `home-text.js` (words, copy IDs).
- One `liveState()` used by the timeline, Week and Home.
- Every Home figure computed in the browser from files the site already loads, plus `stakes` in the league export and `nfl` in the current week file. No new data files.

**Non-Goals:**
- The old site's live note (owner: only `/next/`).
- "What each game is worth" for playoff games or for the week in progress (regular-season next game only; the live run's figures are stored but not drawn).
- A Season tab draft page (the preseason link goes to `season.html`, a placeholder until `next-season`).
- Earlier seasons; Home always shows the current season.

## Decisions

### 1. What each game is worth: from the existing runs
`simulate.game_stakes(result, schedule, week, playoff_teams)` takes the first simulated regular-season week. For each pairing (a, b) it builds the run masks `a_wins = sa > sb` and `b_wins = sb > sa` (ties left out) and reports `mean(seeds[mask, i] <= playoff_teams)` for each side.
- A side with fewer than 200 runs is `None` (1.1.9.4.1).
- Each stored team row gains `"stakes": {"week": 13, "opponent": 9, "win": 0.86, "loss": 0.58}`, or `null` in the playoffs or after week 14.
- The export passes it through unchanged.

Alternative considered: re-running the simulation with the game forced each way. That doubles the run time per Manager (12 extra runs of 10,000) for the same answer within sampling error. The masks cost one pass over arrays already in memory.

Ties: `share_win × win + share_loss × loss` equals the Playoff Forecast within 0.001 when no run ties (scenario in 1.1.9.4). Simulated scores are continuous, so ties are about one run in 10,000.

### 2. Scoreboard in the current week file
`games_export` adds, to the `current` week's payload only, `"nfl": {"fetched_at": …, "games": [{"away", "home", "kickoff_utc", "state"}]}` from `store.read_nfl_week(season, week)`.
- Fantasy and NFL week numbers match through week 17, so the same week number is used.
- The hot run already writes the scoreboard before its export, so live bundles carry it too.

### 3. One `liveState()`
`timeline.js` exports `liveState(weekFile, now = Date.now())` and returns `{ underWay, live, stale, at }`:
- `underWay`: any scoreboard game not `scheduled`. With no `nfl` block (older files, or tests without it), it falls back to any Player with points this week.
- `live`: any game `in_progress`, and `now − fetched_at` is 10 minutes or less.
- `stale`: a game `in_progress` and the read is older than 10 minutes; `at` is `fetched_at`.

The timeline chip, the Week badge (current week only) and Home use it. When `stale`, the badge's place reads "Updated 3:42 PM" (copy). `LIVE_STATES` stays for card states.

The clock is `Date.now()`; layout tests freeze it with Playwright's clock so fixtures can be live or stale.

**Heartbeat (found while applying, owner 2026-11-29).** The relay stores a bundle only when `content_hash` changes, and the hash leaves out times. In a quiet stretch (halftime of a lone game) no bundle would be stored for 15 to 25 minutes, and the 10-minute rule would wrongly show "Updated…". `content_hash` now leaves out `fetched_at` as well, and adds the run's 5-minute slot (`heartbeat_slot`). An unchanged bundle is then stored once per slot, at most 12 extra writes an hour, against about 500 of the 1,000-a-day cap on a full Sunday. The alternative, a 30-minute rule with no heartbeat, was declined.

### 4. Which Home state
`home.js` picks one state per draw, in this order:

| State | Test |
|---|---|
| Off-season | the last playoff week in the games index is `final` |
| Preseason | current week is 1 and not `underWay` |
| Playoffs | current week is a playoff week |
| Game board | current week `underWay` |
| Before kickoff | otherwise |

"Out of date" isn't a separate layout: it is `liveState().stale`, shown in the title.

The playoffs state uses the game board or before-kickoff layout by `underWay`, with grouped games and the Title chart.

### 5. Layout and sections
`index.html` gets `#home-title` (week name, Live badge, "Open Week" link, data time), then section slots: `#home-lead`, `#home-games`, `#home-movement`, `#home-watch`, `#home-stories` and `#home-recap`. `home.js` fills or hides each slot.

The order is set in CSS with `grid-template-areas` per state (`body[data-home="board|ahead|preseason|offseason"]`):
- **Game board, at 1000 px and wider:** games in a two-column card grid (8 of 12 columns) beside the movement panel (4 of 12), as on R3-Home; then the watch band, the storylines in three columns (bubble, swings, recap card).
- **Before kickoff:** the recap card full width first, then matchups beside the movement panel, then the two look-ahead storylines.
- **700 to 999 px:** games in two columns across the full width; the movement panel moves below them.
- **Below 700 px:** one column in board order (H1).

### 6. Movement chart shared
`movementHtml` moves from `week-recap.js` into `site/next/movement.js` as `movementChart(rows, ctx, { title, measureLabel, link, extra })`. Rows are `{ user, before, after }`; `extra` adds Final and Semis columns for the playoffs. `week-recap.js` imports it, so the Week tab's output doesn't change (its tests guard that).

Home builds the rows from the league export: `after = team[measure]`, `before = after − change[measure]`, with measure `playoffs` (or `title` in the playoffs). In the preseason it uses `preseason.json` `seasons[latest].teams[].playoffs` as the before dots with no after (dots only).

Eliminated Managers in the playoffs are those with a Title Forecast of 0 before the week; they drop out.

### 7. Record watch rules (`home-watch.js`, pure functions)
Inputs: the current week file, the latest recap (`season_best_players`, `season_table`, `week`), `records.json` and the week number. It checks, for every starter with points and every team:
- **best Player game:** above the `ALL` season best, or above `best_games.ALL[0]` (league record);
- **position bests:** each position in `season_best_players` other than `ALL`;
- **team score:** `points_so_far` above the season table's highest weekly score, or above `weekly.high_team[0]`.

Season bests count only from week 4, as in the recap. Results are ranked league record first, then by how far past the mark, and cut to 3.
- **Place in history:** 1 + the number of list entries above the points, shown only when 25 or less, as an ordinal word ("Seventh").
- **The bar:** points ÷ league record, capped at 100%.

The same Player can top `ALL` and his position. Then one band names both ("also the season's best RB game"), as on PH-Home.

### 8. Storylines and the recap card (`home-text.js`)
- **Bubble:** Managers whose start-of-week Playoff Forecast (`playoffs − change.playoffs`) is from 0.15 to 0.85, ordered by it, highest first. Each row gives Leading or Trailing (score), the live score line and the win probability. The headline counts them ("All four bubble teams are playing for their season"; one or two get their own wording; none hides the card).
- **Swings:** every starter in the week file with `wpa`, ranked by `|wpa|`, top 4. Blue bar right for help, red for hurt.
- **Most at stake:** for each upcoming pairing, gap = max over both sides of `win − loss`, top 3 games, each naming the Manager with the larger gap and both figures.
- **Bubble, next games:** the same bubble rule on the current Forecast, with opponent and win probability.
- **Recap card:** `storyText(recap.lead)` headline, plus a "Plus …" line. It joins up to 3 phrases from the recap's other findings and new records, in score order: "a league record", "two upsets", "the week's best lineup choices", "a seven-game losing streak", and so on. Each phrase is a template keyed by finding kind.

All words carry copy IDs (NX-212 and on) and pass the nomenclature test: "win probability" and "Forecast", never "chance" or "odds".

### 9. Phone (H1) and touch
Below 700 px every section is one column, cards full width, the movement panel full width with 104 px names. Card links and the "Open Week" and "Season" links are at least 48 px tall. No sideways page scroll at 360 px.

### 10. Tests with frozen states
`tests/layout/test_next_home.py` uses the `reload_with(page, routes)` helper style from `test_next_week_final.py` to serve edited copies of the real files:
- **game board:** week 12 with an `nfl` block marked in progress;
- **before kickoff:** week 13 as current, no games started;
- **stale:** a frozen clock 13 minutes after `fetched_at`;
- **preseason:** current week 1, nothing kicked off;
- **playoffs:** week 16 as current;
- **off-season:** week 17 final with a champion.

Views `next-home-board`, `next-home-ahead`, `next-home-preseason`, `next-home-playoffs` and `next-home-offseason` go into `tests/layout/controls.py`, with the controls "next home game cards", "next home open week" and "next home recap link".

## Risks / Trade-offs

- **[ESPN states lag our scores, or the reverse]** The badge and the scores come from the same refresh, so they move together. → Accepted. The badge says what the last refresh saw.
- **[The visitor's clock is wrong]** A clock ahead by more than 10 minutes shows "Updated…" during games. → The time shown is still true. Accepted.
- **[Thin samples in the stakes]** A 90% favourite's loss side has about 1,000 runs (± 1.6 points). → The 200-run floor. Figures are rounded to whole percent.
- **[Stored Forecast files grow]** About 80 bytes per team per Forecast. → Negligible.
- **[Season bests from last week's recap]** If the latest recap is missing (being written), the watch has no season bests. → Only league records are watched until it arrives.
- **[`week-recap.js` refactor]** → The `next-week-final` layout tests run unchanged.

## Migration Plan

- Deploys with the normal stamp. Stored Forecasts gain `stakes` on the next cold run.
- Older stored Forecasts lack the key, and Home hides the Playoffs line when `stakes` is missing.
- Rollback: revert the commit. The data stays compatible, since the new keys are only added.
