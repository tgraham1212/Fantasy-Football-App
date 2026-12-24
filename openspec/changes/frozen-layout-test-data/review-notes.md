# Review Notes: Frozen Layout Test Data

## Probe Before Building (Design Risk 1), 2026-12-23

The records of `ddb3a920` (2026-12-13 15:34 UTC) were extracted with `git archive` and built with today's code
(`python -m ffapp --data <tmp>/data --site-data <tmp>/site-data build`): exit 0 in 43 s, nothing in the repo
touched. Both leagues came out with current week 14 and the Forecast as of week 13. The build warns that
Projections for weeks 15 to 17 are missing and uses week 14's; on 2026-12-13 those came from the build cache,
which is not committed. The warning does not change any file's structure.

## Snapshots and Reproducibility (Tasks 1.3, 1.4; 9.4.6.2), 2026-12-23

| Phase | Records | Fixed time | Files | Archive | Build |
|---|---|---|---|---|---|
| regular-season | `ddb3a920` | 2026-12-13T15:34:29Z | 2,395 | 5.3 MB | 96 s |
| playoffs | `c03de69d` | 2026-12-23T14:52:42Z | 2,401 | 5.4 MB | 87 s |

- Inside the regular-season snapshot both leagues have current week 14 and Forecasts as of week 13; the records
  show `in_season` with week 13 scored. Inside the playoffs snapshot: current week 16, Forecasts as of week 15;
  the records show `post_season` with week 15 scored.
- Every `generated_at` and the index's `last_refresh` carry the phase's fixed time.
- Each phase was built twice with `python -m ffapp layout-snapshot <phase>` and the archives compared with `cmp`:
  identical bytes for both phases on the first try.

## First Layout Runs on Frozen Data (Task 2.4), 2026-12-23

- **Run 1** (`tools/layout_run.py`, 7 local shards): 864 tests in 15.3 min, inside the 20-minute target. 25 failed,
  all with one cause: `tests/layout/game_states.py` read `site_data()` without importing it (the import was
  dropped while `datetime.now` was replaced). Fixed by restoring the import; no expectation, page or baseline
  changed. A check of every changed module for the renamed names (`site_data`, `snapshot_now`, `clock`, and the
  removed `SITE_DATA`) found no other gap.
- After the fix, the 25 tests' files (`test_next_week.py`, `test_next_shell.py`) passed except one, which timed
  out waiting 8 s for a game's lineup rows under load and passed alone in 15 s.
- No test besides `test_next_week_final.py` and the `next-week-playoffs` page state needed the playoffs: every
  other test passed against the regular season.

## The Deployed-Code Layout, Rehearsed (Task 4.2), 2026-12-23

The workflow's link step was run as written on Linux (WSL), on fresh clones: `main` at the root and the same
commit standing in for `site-deployed` in `deployed/`. From `deployed/`, `ffapp` loaded from `deployed/src`;
an offline `python -m ffapp build` finished in 28 s and wrote 2,401 files into the root's `site/data` and the
derived data into the root's `data/`; the index's `last_refresh` equalled the root's last records commit
(2026-12-23 14:04:31), so `git log` through the link reads `main`'s records; `git add data` and
`python -m ffapp hold-tallies` worked at the root, with only records staged.

The design's first plan moved the build cache's `site/data` path under `deployed/`. GitHub's cache matches on
its list of paths, so the Site deploy and the hot runs would no longer have found the cold run's cache; the
paths stay at the root instead and `deployed/site/data` links to the root's `site/data` (design decision 5).

## Second Layout Run, Structure Check and Unit Tests, 2026-12-23

- **Run 2** (no code change after the import fix): 864 tests in 14.2 min, all passed; one,
  `test_next_manager_trades.py::test_every_trade`, only on its retry (a 15 s wait for the History page under load,
  seen in run logs since 2026-12-11, not from this change). The two whole-site accessibility tests ran in it and
  check `next-week-playoffs`, so both phases are covered.
- **Structure check** (`test_snapshots_match_the_code`): passes in 3 min for both phases. With a scratch
  `"scratch_probe": 1` added to the week files' export it failed with lines such as
  `playoffs | dynasty/games/week_01.json | new keys scratch_probe`; the edit was undone.
- **Unit tests:** one failure, `tests/test_next_site.py::test_pages_deploy_at_the_root`, which expected the cold
  run to upload `site`; it now uploads `deployed/site`, the deployed code's whole site folder. The test now expects
  that path for the cold run.

## First Runs on GitHub (Tasks 6.2 and 6.3), 2026-12-23

- **Site deploy of the push** (run 51384859129, commit 0fe93982): passed. The tests ran from 16:42:15 to 16:53:23
  UTC (11:08; the longest shard, #2, took 11:07) and the whole run, deploy included, took 12:30. `site-deployed`
  then pointed at 0fe93982. The shards built no site data and served the checked-in snapshots.
- **Cold runs:** 30 between the push and 00:20 UTC; 29 passed. The one failure (run 51403328969, 18:11 UTC)
  stopped at Sleeper's API: `HTTP 404 from https://api.sleeper.app/v1/league/...` on the dynasty history walk,
  after the redraft sync had run; the next run passed. Run 51469197792 checked out `site-deployed` into
  `deployed/`, installed `ffapp` from there (`Obtaining file:///.../deployed`), committed the records at the root
  (`b2c5edc9..13fca9a4 main -> main`), uploaded `deployed/site` with `--dereference` and deployed. The live
  `data/index.json` then carried that run's `last_refresh` (2026-12-24T00:03:22Z).
- **Hot runs:** 29 of 29 passed, each with the same checkout, link and install from `deployed/`.
- **Live fingerprint:** `version.json` reads `{"code": "33487eb899"}`, equal to the fingerprint of
  `site-deployed`'s `site/` (this change touched no site code, so the fingerprint did not move).
