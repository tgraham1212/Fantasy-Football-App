# Proposal

## Why

Nothing on the redesigned site says who scored the most this week across the whole NFL: the Week page shows
each game's Players, and the recap shows Managers. The owner wants a leaders strip in the manner of a sports
channel's ticker, on every page, and the recap's top Players beside its season table (owner, 2026-12-12, from
the Design Pass Mockup). This is the last change before the cutover.

## What Changes

- **Leaders file:** each league gets a leaders file with, for every week of the season and for the season so
  far, the 5 Players with the most points at each position the league can start (dynasty QB, RB, WR, TE, DEF;
  redraft adds K), scored with that league's scoring, every NFL Player counted. Each leader says where he was:
  started by a Manager, on a Manager's bench, or a free agent.
- **Live:** the hot run rebuilds the leaders file with the week's stats and carries it in the live bundle, so the
  week's leaders move with the scores during games.
- **Leaders strip (1000 px and wider, every `/next/` page):** under the header, the week's leaders scroll through
  once, quarterbacks to defences, then the label turns over to the season's leaders, which scroll through once,
  and it turns back. It stops under the pointer or keyboard focus, has a pause button kept for the visit, and its
  label is a button that switches lists at once. Under reduced motion nothing moves. Before the week's first
  kickoff it shows the season's leaders only; in the off-season, the last season's.
- **Recap top Players:** beside the recap's season table, the top 3 at each startable position for that week,
  each with his Manager or a Bench or Free agent tag. The season table keeps its Manager column and its Record
  and Points columns in view while its week columns scroll.

Not changed: the classic site, phone and tablet layouts below 1000 px (no strip), the recap file and its
engine.

## Capabilities

### New Capabilities

- `league-leaders`: the per-league leaders file: positions, depth, scoring, week and season lists, and where
  each leader was that week.

### Modified Capabilities

- `live-refresh`: the hot run's bundle also carries each league's leaders file, rebuilt from the week's stats.
- `next-site`: the leaders strip on every page at 1000 px and wider, its cycle, controls and motion rules.
- `week-page`: the recap's top Players beside the season table.

## Impact

- **Code:** a new `src/ffapp/leaders.py`, called from the site export (`src/ffapp/export.py`) and so from both the
  cold build and the hot run; `src/ffapp/hot.py` (`bundle_files`) adds the file to the bundle. On the site, a new
  `site/next/leaders.js` and `site/next/leaders.css` loaded by the shell on every page; `site/next/week-recap.js`,
  `site/next/week.js` and `site/next/week.css` for the rail.
- **Data:** `site/data/<league>/leaders.json` (derived, not in git), listed in `site/data/index.json`.
- **Tests:** a new `tests/test_leaders.py`; `tests/test_hot.py`; a new `tests/layout/test_next_leaders.py`;
  `tests/layout/test_next_week_final.py`; controls in `tests/layout/controls.py`.
- **Docs:** a new `docs/leaders.md` with `tools/leaders_diagram.py`; `docs/next-site.md`, `docs/refresh-modes.md`
  and `docs/recap.md` where they describe the bundle and the recap; `Calculations.txt` gains a section for the
  leaders lists.
- **Budgets:** the bundle grows by two small files (about 30 KB together); KV writes are unchanged, since an
  unchanged bundle is not written. The layout check gains about 15 tests against its 20-minute target.
