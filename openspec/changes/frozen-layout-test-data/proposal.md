# Proposal: Frozen Layout Test Data

## Why

The browser layout check reads the live build of `site/data`, so its answer depends on the day it runs: once the regular season ended, 10 Season, Week and Players tests began failing, and the Site deploy has failed every run since 2026-12-18. Meanwhile the cold refresh publishes whatever site code is on `main` without the layout check, so the gate that fails does not stop anything going live. The check needs to give the same answer on any day, and the gate needs to be the only way code reaches the live site.

## What Changes

- The layout check serves each page from a checked-in, built data snapshot of a named season phase instead of the live build, with the browser's clock fixed to the snapshot's time.
- Each layout test names the season phase it needs (regular season when it names none). Phases now: regular season (the records of 2026-12-13 15:34 UTC, week 14, the last regular-season week, when the whole check last passed) and playoffs (the records of 2026-12-23 14:36 UTC, week 15 final, week 16 next). Post-season is captured after week 17 is final (2027-01-05 or later); preseason when the 2027 preseason begins (about August 2027), since no records from before week 1 are stored.
- A new command, `python -m ffapp layout-snapshot <phase>`, rebuilds a phase's snapshot from the records at its pinned commit, with a fixed clock and simulation seed, so the same code always writes the same files.
- A unit test rebuilds each snapshot from its pinned records in CI and fails, naming the phase, file and key, when the current code writes a different structure than the checked-in snapshot holds, so a stale snapshot is caught where the change that made it stale is pushed.
- The tests that read today's data to build their own expectations read the snapshot instead; the overlays that fake live states (game, home, leaders states) keep working on top of it.
- The cold refresh and the hot runs build and publish with the code of the last Site deploy that passed its tests, taking only the stored records from the newest `main`. A passing Site deploy marks the commit it deployed. **BREAKING** (for the workflow, not visitors): a push no longer goes live through the next refresh; it goes live when its Site deploy passes.
- New feature doc `docs/layout-check.md` with its diagram; `docs/refresh-modes.md` and its diagram updated for the deployed-code rule.

## Capabilities

### New Capabilities
<!-- none: the frozen data belongs to the existing layout check -->

### Modified Capabilities
- `layout-checks`: adds 9.4.6 (frozen phase data) and its children: each test names its phase, one command rebuilds a snapshot reproducibly, and a test catches a snapshot out of step with the code.
- `refresh-scheduling`: adds 5.6.3 (the refresh and hot runs publish only code that passed its Site deploy) and 5.6.3.1 (a passing deploy marks the commit it deployed).

## Impact

- **Tests:** `tests/layout/conftest.py` (snapshot site copy per phase, fixed browser clock, phase marker), `tests/layout/*_states.py` and the tests that call `datetime.now` or read the live build, new `tests/layout/snapshots/` (one compressed snapshot per phase, about 6 MB each, and a phase list with pinned commits, times and seeds), new `tests/test_layout_snapshots.py`.
- **Code:** a new `src/ffapp/layout_snapshot.py` and CLI command; a fixed clock reachable by the build (the Forecast's live-week choice and the files' generated-at stamps); the simulation seed passed through the build.
- **Workflows:** `.github/workflows/site.yml` (layout shards read the snapshots instead of building site data; the unit job runs the snapshot check, which needs the pinned commits fetched; a passing deploy moves the `site-deployed` branch), `refresh.yml` and `hot.yml` (build and publish with the `site-deployed` code). GitHub Actions minutes: the layout shards skip their data build; the unit job gains one build per phase, in parallel with the shards, so the run stays within 20 minutes.
- **Repository size:** about 12 MB now (two phases), and about 6 MB more each time a snapshot is rebuilt because the data's structure changed.
- **Docs:** new `docs/layout-check.md` and `tools/layout_check_diagram.py`; `docs/refresh-modes.md` and `tools/refresh_modes_diagram.py`; the requirements diagrams and `openspec/inspection-checklist.md` rows for `layout-checks` and `refresh-scheduling`.
- **Risk:** records pinned months ago may stop loading as the code changes; the fix is to re-pin that phase to a newer commit of the same phase, which the command makes a one-line change.
