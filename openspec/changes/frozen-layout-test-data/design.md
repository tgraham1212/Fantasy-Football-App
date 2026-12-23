# Design: Frozen Layout Test Data

## Context

See proposal.md, Why. The state this design works from:

- **Where the layout check's data comes from.** `tests/layout/conftest.py::site_copy` copies `site/` (code and data) into a temporary folder, stamps it and serves it. On a laptop it uses whatever `site/data` is on disk, building it only when missing; in CI the layout shards build it first through `.github/actions/site-data` from the newest build cache or the records.
- **How tests get their expected values.** About a dozen test and helper modules hold `SITE_DATA = <repo>/site/data` at import and read files from it (`read(rel)`, `week_file(n)`, `games_index()`). Some do so at collection time, to build parametrize lists.
- **What decides the season phase.** Only the stored records: `data/leagues/<league>/<season>/league.json` (`status`, `settings.leg`, `settings.last_scored_leg`) and the matchups. Today's records are `post_season` with week 15 scored. The records of 2026-12-13 15:34 UTC (commit `ddb3a920`) are `in_season`, week 14, with week 13 scored.
- **Where the build reads the clock.** `ffapp build` runs offline from the committed records. Five places use the clock for logic, and each already accepts `now`: the Forecast's live week (`odds.simulate_league`), `games.update_games`, `views.live_actual_view`, `slates.capture_slates` and `tallies`. About 20 more use it only for `generated_at` stamps. When no run is on record, the build's "data as of" time comes from the last git commit. The simulation seed already defaults to one derived from league, season and as-of week, so it repeats.
- **Where the browser reads the clock.** Twice: `site/timeline.js` (the live state's age) and `site/player.js`. Tests that fake live states (`game_states.py`, `home_states.py`) stamp bundles `datetime.now() - minutes`, and `test_next_shell.py` compares a time with now.
- **What the CLI already accepts.** `--data`, `--site-data` and `--config` paths, so a build can read records from one folder and write site data to another.
- **How code reaches the live site.**
  - `refresh.yml` (the cold run) checks out `main`, installs it, syncs, builds, commits `data/` and publishes `site/`.
  - `hot.yml` builds from `main` and puts the live bundle on the relay.
  - `site.yml` runs the unit job and 8 layout shards, then deploys.
  - All three share the `refresh-odds` concurrency group, except the hot runs.

## Goals / Non-Goals

**Goals:**
- The same code gives the same layout result on any day, on a laptop and in CI alike.
- A snapshot can be rebuilt with one command, and the rebuild's diff shows only what the code changed.
- A snapshot that no longer matches the data the code writes fails in the push that caused it, with the command to fix it in the message.
- Code reaches the live site only through a code-push deploy that passed.

**Non-Goals:**
- A synthesized preseason or post-season. Rolling records back would fake a state Sleeper never produced; real records are captured when those phases arrive.
- Changing what any page draws, or any requirement of a page.
- Making the unit tests (outside `tests/layout`) use the snapshots. They use their own fixtures today.
- Gating the hot runs' live bundle on a layout check. The bundle is data; 5.6.3 only pins the code that builds it.

## Decisions

### 1. A snapshot is the built `site/data` of a phase, compressed and checked in

**What it is:** `tests/layout/snapshots/<phase>.tar.gz`, about 6 MB each, holds the whole `site/data` tree. Next to it, `tests/layout/snapshots/phases.json` lists for each phase its records commit, its fixed time ("now") and a short note.
- **regular-season:** commit `ddb3a920`, now `2026-12-13T15:34:29Z`.
- **playoffs:** the 2026-12-23 data commit, `0f312f70` or the last one before the apply starts, with that commit's time.
- **post-season and preseason:** listed as pending, with no file yet.

**Why the whole tree:** pages follow links into player, Manager and history files that no test names. A trimmed copy would break those pages in ways the check cannot see.

**Alternatives considered:**
- Uncompressed JSON in git. It is 54 MB of working tree per phase.
- A trimmed subset.
- Building at test time. The owner chose a checked-in snapshot. It keeps each of the 8 shards from paying for a build, and the values stay stable when the code changes numbers.

### 2. `python -m ffapp layout-snapshot <phase>` makes a snapshot

The command takes four steps:
1. It extracts `data/` at the phase's commit with `git archive` into a temporary folder.
2. It runs the build steps with `--data <tmp>/data --site-data <tmp>/site-data`, the current `config/leagues.yaml`, the phase's fixed time and the default derived seed.
3. It writes the tree as a tar with sorted names, zero mtimes and a fixed owner, compressed with gzip at mtime 0, so the same files give the same bytes.
4. It accepts `--check`, which builds the same way into a temporary folder and compares key structure (decision 4) instead of writing.

**The fixed time:** it reaches the build through a single `ffapp.clock.now()`. That function returns the time the command sets (or the `FFAPP_NOW` environment variable), and otherwise the real time. The 5 logic sites and the ~20 `generated_at` stamps call it in place of `datetime.now(timezone.utc)`. That makes "byte for byte" reachable (9.4.6.2).

**Not passing `now=` down each call chain:** that touches every step's signature for a value that is the same everywhere in one run.

### 3. Each test's phase reaches the data reads and the server through one place

- **Naming the phase:** a test names its phase with `@pytest.mark.phase("playoffs")`, or a module with `pytestmark`. An unnamed test is `regular-season` (9.4.6.1).
- **Setting it per test:** an autouse fixture sets the current phase before each test.
- **The data reads:** `SITE_DATA / rel` becomes `site_data() / rel`, a function in `tests/layout/snapshot.py`. It returns the extracted folder of the current phase; each phase is extracted once per session, in about 1 to 2 seconds.
- **The server:** `base_url` serves the copy for the current phase. The site code is copied once, the phase's data is laid over it, it is stamped, and one local server runs per phase, started on first use.
- **The clock:** `open_page` sets the browser clock with Playwright's `page.clock.set_fixed_time(now)`, which fixes `Date.now()` and leaves timers running. The helpers that stamp bundles use `snapshot_now()` instead of `datetime.now()`.
- **Reads at collection time,** before any test has started: these use the regular-season data. A module that needs another phase at collection time names its phase in `pytestmark`, which the collection read honours.
- **A missing phase:** a test that names a phase with no snapshot fails with the test's name and the phase. It is not skipped.

**Why not one pytest session per phase:** the 8-shard split (9.4.3.3) assumes every layout test runs in one session. Per-phase sessions would double the jobs or nest a phase loop inside each shard, with little gained.

### 4. "In step with the code" compares key structure, not values

**What is compared:** for each phase and each file, the set of key paths in the JSON, with list positions folded (`games[].teams[].seed`). The comparison runs between the checked-in snapshot and a fresh build of the same phase's records by the current code. Files present in one copy and not the other count too.

**The failure message:** it names the phase, the file and up to 10 keys, then the command `python -m ffapp layout-snapshot <phase>`.

**Why structure only:**
- The tests compare a page with the same snapshot it was drawn from, so changed numbers cannot make them wrong (scenario "Changed numbers only").
- Comparing values would force a 6 MB rebuild with every change to a calculation.
- Comparing against today's live build instead of the pinned records would report keys that only exist in another phase (byes in a playoff week) as drift.

**Where it runs:** `tests/test_layout_snapshots.py::test_snapshots_match_the_code` runs in the unit job of `site.yml`. It needs the pinned commits there, so it fetches them by hash (`git fetch origin <sha>`), and it skips with a message on a laptop without them.

**Cost:** one build per phase, about 1 to 2 minutes each, in the unit job. That job runs alongside the 8 layout shards (about 10 minutes), so the 20-minute budget (9.4.3.2) holds.

### 5. The cold run and the hot runs run the deployed code against `main`'s records

**Marking the deployed commit:** the `site.yml` deploy job, after a successful publish, moves `site-deployed` with `git push origin HEAD:refs/heads/site-deployed --force`. The job's `contents` permission becomes `write`. The branch is a pointer, never a working branch.

**The cold run (`refresh.yml`):**
1. It checks out `main` at the root, which holds the records, the workflow and the commit step.
2. It checks out `site-deployed` into `deployed/`.
3. It replaces `deployed/data` with a link to `../data`.
4. It installs `deployed/` and runs every `ffapp` step from `deployed/`.
5. The commit step still runs at the root (`git add data`).
6. The build cache paths stay at the root, the same in every workflow: `deployed/site/data` is a link to the root's `site/data`. (Found during the apply: GitHub's cache matches on its list of paths, so moving `site/data` under `deployed/` would have left the Site deploy and the hot runs unable to find the cold run's cache.) It uploads `deployed/site`.

**The hot runs (`hot.yml`):** they do the same without the commit step.

**A missing `site-deployed`:** the checkout step fails, which is a failed required step (5.5.3). No fallback to `main` exists, because that would silently reopen the gap this closes.

**Alternatives considered:**
- Running the layout check inside each refresh. That is about 80 shard-minutes every 15 minutes in season, and slower data.
- Leaving things as they are and writing it down. The owner chose the deployed-code rule.

**What stays ungated:** workflow files themselves still take effect from `main` at once. The proposal accepts this; the inspection row notes it.

### 6. Feature docs

**New:** `docs/layout-check.md`, with its diagram drawn by `tools/layout_check_diagram.py`. It covers:
- the phases;
- the snapshot command;
- the data path in the check;
- the structure check;
- how to add a phase.

It is registered in `tests/test_feature_docs.py` with `tests/layout/conftest.py`, `tests/layout/snapshot.py`, `src/ffapp/layout_snapshot.py` and `tools/layout_run.py`.

**Updated:** `docs/refresh-modes.md` and `tools/refresh_modes_diagram.py`, for the deployed-code rule and the `site-deployed` branch.

**Unchanged:** `Calculations.txt`, because no calculation changes.

**Glossary:** "Season phase" and "Layout snapshot" are added to `openspec/glossary.md`.

## Risks / Trade-offs

- **[Pinned records stop loading as the code moves on]** For example, a record format changes. → The snapshot check fails with the build's error. The fix is to re-pin that phase in `phases.json` to a newer commit of the same phase and rebuild; `docs/layout-check.md` says how. Regular season can be re-pinned each September.
- **[The frozen data shows accessibility findings the live data hid]** For example, in the playoffs phase. → They are fixed in this change, not baselined (baselines only shrink).
- **[Repository growth]** About 6 MB per phase each time a structure change forces a rebuild. → It is measured in the inspection row. If it passes about 200 MB a season, a later change trims player files or moves snapshots to a release asset.
- **[Collection-time reads use the regular-season data]** → Modules that parametrize from data name their phase at module level, and a test catches a phase marker that disagrees with the module's.
- **[Workflow edits are not gated]** → They are noted in `docs/refresh-modes.md`. Workflow edits are rare and reviewed in their own changes.
- **[The first deploy fails]** If the push's own Site deploy fails, the refresh keeps publishing the code that was live before the push, because `site-deployed` was created there by hand. → That is the rule working. The fix goes in a follow-up push, and the live site never runs untested code in between.

## Migration Plan

One push carries the whole change. Two pushes would not work: the `refresh-scheduling` delta names workflow tests, and `tests/test_requirements.py` fails a push whose named tests do not exist yet.

1. **Mark the live code by hand.** Before pushing, find the commit the live site runs: the live `version.json` fingerprint equals `python -m ffapp site-hash` of that commit's `site/`. Create `site-deployed` there. From then on, the refresh publishes that code until a deploy passes.
2. **Push the change.**
   - The Site deploy runs the layout check on the frozen data. When it passes, the deploy moves `site-deployed` to the pushed commit. That is the first passing deploy since 2026-12-13.
   - The next cold run's log should show it built from `deployed/` and committed records at the root.
   - The live `version.json` fingerprint should equal the deploy's.
3. **Show the gate holds without breaking `main`.**
   - Push a later commit that touches `tests/`, which starts a Site deploy under its path filter.
   - Before its tests finish, start a cold run by hand. The cold run takes the concurrency group only for its own run, and the Site deploy's tests do not hold it.
   - Check that the live `version.json` still carries the previous deploy's fingerprint after that cold run, and the new one only after the deploy passes.
   - If the timing cannot be arranged, a push whose deploy fails for any reason later serves the same check.
4. **Post-season capture,** after week 17 is final (2027-01-05 or later). Run `python -m ffapp layout-snapshot post-season --pin <commit>` and commit it.

**Rollback:** revert the workflow edits to `refresh.yml` and `hot.yml`. The refresh then builds from `main` again, and `site-deployed` is left unused.
