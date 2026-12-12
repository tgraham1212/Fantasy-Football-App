# Design

## Context

See proposal.md for the motivation. The look is the Design Pass Mockup's Leaders Strip board as the owner chose
it on 2026-12-12 (week scrolls, turns to season, season scrolls, turns back) and its Weekly Recap board with the
rail beside the table.

What the code already provides:

- `data/stats/<season>/week_NN.json` holds a stat line for every Player who played (314 in 2026 week 13), free
  agents included; `stats.actual_points(record, scoring)` scores one under a league's rules (6.4.3).
- `data/leagues/<key>/<season>/matchups/week_NN.json` gives each roster's `players` and `starters` for the week;
  `rosters.json` gives the latest rosters.
- Each league's `league.json` lists `roster_positions`: dynasty `QB RB RB WR WR TE FLEX DEF`, redraft adds `K`.
- `export_site()` writes every site file and `site/data/index.json`; the hot run already calls it into a scratch
  folder, then `bundle_files()` picks the files that go into the live bundle.
- On the page, `updates.js` lays a newer bundle over the deployed files and calls the shell's `load()`, which
  re-renders the header and calls every `onShell` listener.

## Goals / Non-Goals

**Goals:**

- One leaders file per league, built the same way by the cold build and the hot run.
- A strip that keeps moving smoothly through live updates and page loads, and is fully usable with a keyboard
  and with motion off.

**Non-Goals:**

- Leaders for past seasons, or a leaders page of its own.
- Any change to the classic site.
- Positions a league cannot start (dynasty kickers, defensive Players in IDP slots, which neither league has).

## Decisions

1. **`src/ffapp/leaders.py`, called from `export_site()`.** It reads stats, matchups, rosters and scoring from
   the store and returns the file. Writing it from the export means the cold build and the hot run produce it by
   the same code, and the hot run needs only `bundle_files()` to add the path. *Alternative:* compute leaders in
   the browser from the stats files. Rejected: the stats files are not published, and the page would need each
   league's scoring rules.
2. **File shape.** `site/data/<league>/leaders.json`: `season`, `positions` (the league's startable order),
   `current_week`, `started` (whether any game of the current week has kicked off, from the scoreboard),
   `weeks: {"13": {"QB": [...], ...}}` and `season_top: {"QB": [...]}`. Each entry: `pid`, `name`, `team`,
   `pts` (2 decimals), `where`: `["start", uid]`, `["bench", uid]` or `["fa", null]`. About 15 KB a league.
   It is listed in the league's entry of `index.json` as `leaders`.
3. **Where a leader was.** For a week: a Player in a roster's `starters` is "start" for its Manager, one in its
   `players` but not `starters` is "bench" (taxi and injured reserve count as bench), else "fa". For the season
   list: the same rule applied to the latest week with matchups, falling back to `rosters.json`.
4. **Season points** are the sum of the Player's weekly points under the league's scoring for the season's
   played weeks, including the live week. Ties go by name (6.4.3.1.4).
5. **The strip lives in its own box after the header**, not inside `#site-header`, which `renderHeader()`
   replaces on every load. `site/next/leaders.js` subscribes with `onShell`; on each call it fetches the leaders
   file through `fetchData` (so a live bundle wins), redraws the groups' contents in place and leaves the running
   animation alone (9.9.12.6). It is only built at 1000 px and wider (a `matchMedia` listener adds or removes it).
6. **Motion by the Web Animations API, not a CSS loop.** A pass is one `animate()` of `translateX` from 0 to the
   overflow width at 80 px a second with a 1.8 s hold at each end; on `finish` the label turns over (a 0.5 s
   rotate of the label text) and the other list starts. Pointer over, focus inside or the pause button pause the
   animation; the pause choice is kept in `sessionStorage` so it holds across pages for the tab (9.9.12.2). Under
   `prefers-reduced-motion: reduce` no animation is created, the list box gets `overflow-x: auto`, and the label
   still switches lists. The mockup proved this approach (checked in a browser 2026-12-12).
7. **Before kickoff and off-season** the file says `started: false` (or there is no current week); the strip shows
   `season_top` and never turns over (9.9.12.1.1).
8. **Recap rail.** `week-recap.js` reads the leaders file's list for the recap's week (first three per position).
   At 1000 px and wider the season table and the rail share a row (table `minmax(0, 1fr)`, rail 280 px); below,
   the rail drops under the table. The table's Manager column is already sticky on the left; the Record and Points
   cells become sticky on the right (`position: sticky; right: 0`), so the totals stay in view while weeks scroll
   (2.12.7.5.1).
9. **Copy and controls.** Every new string gets a copy ID; the label button and the pause button go into the
   layout controls registry.

**Feature docs affected:** a new `docs/leaders.md` (Code, Runs, Tests; diagram by `tools/leaders_diagram.py`;
sources, storage, calculation, where it shows), registered in `tests/test_feature_docs.py`; `docs/next-site.md`
(the strip, the recap rail), `docs/refresh-modes.md` (bundle contents) and `docs/recap.md` (the rail beside the
table) updated, with their diagrams redrawn. `Calculations.txt` gains section 36, Leaders.

## Risks / Trade-offs

- [The bundle changes more often, costing KV writes] → leaders change only when scores do, and an unchanged
  bundle is not written; the KV budget test covers it.
- [A long pass with six groups] → about 45 seconds a pass at 1280 px; the label button skips to the other list.
- [The strip adds a box to every desktop page, which could shift content as it loads] → the box reserves its
  48 px height from the first paint at 1000 px and wider; the layout check's overlap test covers it.
- [Sticky Record and Points columns over scrolled week cells] → both get the card background; checked at 1000
  and 1280 px.
- [Layout check time grows] → about 15 tests; report the run time and propose a seventh shard if it passes 24
  minutes.
