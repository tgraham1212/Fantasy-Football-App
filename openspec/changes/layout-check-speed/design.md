# Design

## Context

See proposal.md for the motivation. Current state:

- **One test job.** `site.yml` has `test` then `deploy`. The `test` job runs the whole suite with one `pytest`, layout check included (`LAYOUT_REQUIRED=1`): 787 non-browser tests and 1,348 browser tests.
- **Where the browser time goes.** `test_layout.py::test_control_keeps_the_layout` holds 1,074 of the browser tests. It runs every control that has states through `engine_cases()`: Chromium at 7 widths, plus WebKit and Firefox at 440 and 1280 px. Each case opens a fresh page.
- **Session fixtures.** The browser layout fixtures (`site_copy`, `base_url`, one browser per engine) are session-scoped, so any subset of tests sets them up once.
- **Concurrency.** `concurrency: refresh-odds` is set at the workflow level in `site.yml` and in `refresh.yml`. Requirement 5.6.1 asks only that the code-push *deploy* share the group.
- **Run length.** About two hours on the CI runner (owner's report on the `next-foundation` run) and 54 minutes on the owner's Windows machine.

## Goals / Non-Goals

**Goals:**
- The code-push run takes 20 minutes or less (9.4.3.2), with room for the redesign's added tests.
- No change to what is tested: every test, engine and width still runs on every push.
- No change for local runs.

**Non-Goals:**
- Cutting test cases or engines. That stays a separate decision, if sharding alone isn't enough.
- Speeding up individual tests (page reuse, shorter waits). Worth doing later, but each one risks hiding layout movement.
- The cold run (`refresh.yml`), which runs no tests.

## Decisions

### 1. Shard the layout tests across a job matrix, round robin
- **Workflow:** `site.yml` gets three jobs:
  - `unit`: `pytest --ignore=tests/layout`, with no browser install;
  - `layout`: a matrix over `shard: [1, 2, ..., N]` running `pytest tests/layout` with `LAYOUT_SHARD=${{ matrix.shard }}/N` and `LAYOUT_REQUIRED=1`, using `fail-fast: false` so one failing shard still reports the others;
  - `deploy`: `needs: [unit, layout]`.
- **Selection:** a `pytest_collection_modifyitems` hook in `tests/conftest.py` keeps, from the items under `tests/layout/`, those whose position in the collected order satisfies `index % N == k - 1`. Items outside `tests/layout/` are never touched.
  - An unset or empty `LAYOUT_SHARD` keeps everything.
  - A malformed value (`0/4`, `5/4`, `x`) stops the run with a usage error, so a typo never silently runs nothing.
- **Why round robin over collected order:** the 1,074 control cases are collected in control x engine x width order. Taking every Nth spreads each control's heavier and lighter cases, and the three engines, evenly across shards, with no timing data to keep in step.
- **Rejected:**
  - `pytest-xdist` workers inside one job: a standard runner has 4 vCPUs, and every Chrome, WebKit and Firefox page is CPU-heavy. It would give perhaps 2 to 3 times faster, short of the 6 times needed, and adds a dependency and per-worker servers.
  - Sharding by file: `test_layout.py` alone would be one slow shard.
  - `pytest-split` with stored durations: better balance, but a durations file to keep current and a new dependency, which isn't worth it while round robin is close enough.
- **Fallback:** if the timing run shows round robin leaves the slowest shard more than 25% over the average, weight by file instead. Put each non-`test_layout.py` file whole into the lightest shard, then round-robin `test_layout.py`.

### 2. Choose N by measurement
- The first apply task pushes a branch build (or uses `workflow_dispatch`) with `--durations=50` and the progress lines, to get per-shard times on the real runner.
- Setup per shard is about 3 to 4 minutes (install, build cache restore or offline build, export, Playwright WebKit and Firefox). It is counted against the 20 minutes.
- **Starting point:** 120 minutes of tests / N + 4 minutes of setup <= 18 minutes (leaving a 2-minute margin) gives N = 9. The proposal starts at 8 and adjusts from the timing run.

### 3. Shared setup without duplicating YAML
The `unit`, `layout` and `deploy` jobs each need checkout, Python and the build cache or offline build. The repeated steps go into a local composite action, `.github/actions/site-data/action.yml`, used by all three jobs. That keeps `test_every_workflow_carries_the_same_rebuilt_paths` meaningful: `cache_paths()` learns to read the composite action.
- **Rejected:** YAML anchors, which GitHub Actions does not support.

### 4. Concurrency only on the deploy job
- `concurrency: { group: refresh-odds, cancel-in-progress: false }` moves from the workflow level of `site.yml` to its `deploy` job. Requirement 5.6.1 (the deploy shares the cold run's group) still holds word for word.
- Test jobs no longer queue the cold run, and two pushes' tests can run at once. Their deploys stay in order through the group.
- `tests/test_workflows.py` gains a check that the group is on `deploy` in `site.yml` and still on the cold run in `refresh.yml`.

### 5. Verification of the 20-minute budget
9.4.3.2 is verified by Demonstration: the run time of the first push after this change, recorded in `openspec/inspection-checklist.md` with the date and the shard count.
- A test can't measure a CI run's wall time.
- `tests/test_workflows.py::test_site_tests_run_every_layout_shard` checks the structure: the matrix lists 1..N, each job's `LAYOUT_SHARD` uses the same N, and the deploy needs both test jobs.

Feature docs affected: `docs/refresh-modes.md` (one line: the code deploy, not the code-push tests, shares the cold run's concurrency group). It is updated for accuracy, though `site.yml` is not one of its registered files. No other feature doc is affected.

## Context Budget

| Step | Files read | About |
|---|---|---|
| Workflow and composite action | `.github/workflows/site.yml` | 3k |
| Shard hook and its test | `tests/conftest.py`, `tests/layout/conftest.py` (top) | 3k |
| Workflow tests | `tests/test_workflows.py` | 3k |
| Specs and checklist rows | `layout-checks` 9.4.3, `refresh-scheduling` 5.6.1, `openspec/inspection-checklist.md` (the rows) | 4k |

About 13k tokens read and 6k written.

## Risks / Trade-offs

- **[Shards drift out of balance as tests are added]** → Round robin rebalances automatically. The progress line in each shard's log shows its pace, and 9.4.3.2's inspection is redone when a run goes over.
- **[A setup step fails in one shard (network flake installing WebKit)]** → `fail-fast: false` keeps the other shards' results. A re-run of failed jobs re-runs only that shard.
- **[More Actions minutes]** → N shards repeat about 4 minutes of setup each. On a public repository standard runners are free. If the repository is private, this uses included minutes, so confirm the visibility before applying.
- **[Two pushes' test jobs run at once and both pass]** → Their deploys still queue in order in `refresh-odds`. The later deploy publishes the later commit, as today.
- **[A malformed `LAYOUT_SHARD` runs zero tests and passes]** → The hook fails the run on any malformed value, and an empty selection fails too.

## Migration Plan

1. Land the hook and its test; local runs are unchanged.
2. Land the workflow split. The first push measures, and N is adjusted if needed.
3. Record the run time against 9.4.3.2.
4. **Rollback:** restore the single `test` job. The hook does nothing without `LAYOUT_SHARD`.

## Open Questions

- **Repository visibility** (free vs metered minutes): it doesn't change the design, only whether N should be kept small.
