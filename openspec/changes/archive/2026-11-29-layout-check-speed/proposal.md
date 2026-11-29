# Proposal

## Why

The code-push test run now takes about two hours: the owner saw 27% of tests done after 33 minutes on the `next-foundation` deploy. The layout check's own rationale (`layout-checks` 9.4) and `tests/layout/conftest.py` both assume it stays under 20 minutes. Two things make the slow run costly beyond the wait:
- **Data refreshes are blocked.** The whole `site.yml` workflow sits in the `refresh-odds` concurrency group, so while the tests run, the cold data refresh is queued for the full two hours.
- **The redesign makes it worse.** Every tab change from here adds browser tests.

The layout check has 1,348 tests. `test_control_keeps_the_layout` alone accounts for 1,074 of them (each control with states x 7 Chromium widths + 2 WebKit + 2 Firefox), all run one after another on one runner.

## What Changes

- **Split the test job.** `site.yml` gets:
  - one job for the non-browser tests;
  - a matrix of layout shards that run at the same time on separate runners. Each shard runs a fixed, balanced part of `tests/layout/`.
  - The deploy waits for all of them, as today.
- **Shard selection in the test suite.** A collection hook reads `LAYOUT_SHARD=k/N` and keeps every Nth layout test, in a stable order. It needs no new dependency.
  - Without the variable, all tests run, as today, locally and anywhere else.
  - A test checks that the N shards together run every layout test exactly once.
- **Number of shards from measurement.** A timing run (`--durations`) on the CI runner sets N so that the slowest shard, including its setup steps, finishes within 20 minutes. Adding more later is a one-line edit to the matrix.
- **Only the deploy job holds the concurrency group.** `refresh-odds` moves from the workflow to the deploy job. A deploy still never overlaps a cold run (5.6.1 is unchanged), but a cold refresh no longer waits behind a push's tests.
- **Requirement for the time budget.** A new requirement gives the code-push run a 20-minute limit, so the budget is written down and checked, not only assumed in a rationale.
- **Docs and comments:** the run-length notes in `tests/progress.py` and `tests/layout/conftest.py` are corrected.

## Capabilities

### New Capabilities
<!-- none -->

### Modified Capabilities
- `layout-checks`: adds 9.4.3.2 (the code-push test run finishes within 20 minutes) and 9.4.3.3 (the layout shards together run every layout test exactly once). 9.4.3 Runs on code pushes is unchanged.

## Impact

- **Changed:**
  - `.github/workflows/site.yml`: jobs split, shard matrix, concurrency on the deploy job.
  - `tests/layout/conftest.py`: the shard hook.
  - `tests/test_workflows.py`: shard matrix and concurrency checks.
  - `tests/progress.py`: comment only.
- **New tests:** `tests/test_layout_shards.py`.
- **Unchanged:**
  - What the layout check tests: every test, engine and width still runs on every push.
  - `refresh.yml`.
  - Local runs.
- **Cost:** GitHub Actions minutes rise slightly, because each shard repeats setup (install, build cache, WebKit and Firefox) of about 3 to 4 minutes. On a public repository standard runners are free; the repository's visibility should be confirmed.
- **Feature docs:** `docs/refresh-modes.md` registers `.github/workflows/refresh.yml`, not `site.yml`, so no registered doc is affected. Its note on deploys and the cold run's concurrency group gets one line.
- **Alongside `week-data`:** this change touches only workflow and test files, so it can be built and pushed before, after or alongside `week-data` without the two changes touching the same files.
- **Context budget:** files read about 15k tokens (`site.yml`, `tests/layout/conftest.py`, `tests/test_workflows.py`, `tests/progress.py`, the `layout-checks` and `refresh-scheduling` spec sections); files written about 6k.
