# Tasks

## 1. A Fixed Clock and the Snapshot Command

- [x] 1.1 Add `src/ffapp/clock.py` with `now()`: the time a caller set, or the `FFAPP_NOW` environment variable, else the real UTC time. Replace `datetime.now(timezone.utc)` with it in the build's logic sites (`odds.simulate_league`, `games.update_games`, `views.live_actual_view`, `slates.capture_slates`) and every `generated_at`/`made_at`/`built_at` stamp the build writes; leave `tallies.hold_tallies` and the sync's `date.today()` alone (not part of a build). Write `tests/test_clock.py` first: with a time set, a build step's `generated_at` equals it. Verify: the new test fails before the change and passes after, and `python -X utf8 -m pytest tests -q --ignore=tests/layout` passes.
- [x] 1.2 Add `src/ffapp/layout_snapshot.py` and the `layout-snapshot <phase> [--check] [--pin <commit>]` command (design decision 2): extract `data/` at the phase's commit with `git archive`, build into a temporary folder with `--data`/`--site-data`, the phase's fixed time and the default derived seed, and write `tests/layout/snapshots/<phase>.tar.gz` with sorted names, zero mtimes and a fixed owner (gzip mtime 0); `--pin` records a new commit and its time in `phases.json`. Write its unit tests first in `tests/test_layout_snapshots.py` with a two-file fake tree: the archive's bytes repeat, and names are sorted. Verify: those tests pass.
- [x] 1.3 Create `tests/layout/snapshots/phases.json` with `regular-season` (commit `ddb3a920`, `2026-12-13T15:34:29Z`), `playoffs` (the last data commit before the apply starts, at or after `0f312f70`, with its time), and `post-season` and `preseason` as pending. Build both snapshots with the command. Verify: the build of `ddb3a920` runs with today's code (if it fails, stop and report: design risk 1); each archive is about 6 MB; `league.json` inside shows `in_season` with week 13 scored, and `post_season` with week 15 scored.
- [x] 1.4 Rebuild each snapshot a second time and compare the archives (9.4.6.2). Verify: identical bytes; record the result, sizes and build minutes in the change's review notes for the inspection row. If any file differs, find the source of the difference (an unsorted set, a stamp missed by 1.1) and fix it before going on.

## 2. The Layout Check Reads the Snapshots

- [x] 2.1 Add `tests/layout/snapshot.py` (design decision 3): the `phase` marker, `current_phase()`, `site_data()` (the extracted data of the current phase, extracted once per session), `snapshot_now()`, and a failure naming the test and phase when a phase has no snapshot. Register the marker in the pytest configuration. Verify: `tests/test_layout_snapshots.py::test_every_named_phase_has_a_snapshot` and `::test_unnamed_tests_get_the_regular_season` (both collect `tests/layout` without a browser) pass.
- [x] 2.2 Change `tests/layout/conftest.py`: an autouse fixture sets the phase from the test's marker; `site_copy` copies the site code once (without `site/data`) and lays each phase's data over its own copy, stamped as a deploy stamps it; `base_url` serves the current phase's copy, one server per phase started on first use; `open_page` fixes the browser clock to `snapshot_now()` with `page.clock.set_fixed_time`. The check no longer builds or reads `site/data`. Add `test_site_copy_serves_the_snapshot` (9.4.6). Verify: that test passes, and deleting `site/data` locally leaves the layout check able to start.
- [x] 2.3 Replace every `SITE_DATA / ...` read in `tests/layout` with `site_data() / ...`, and every `datetime.now(...)` in the state helpers and tests (`game_states.py`, `home_states.py`, `leaders_states.py`, `test_next_shell.py`) with `snapshot_now()`. Verify: `grep -rn "SITE_DATA\|datetime.now" tests/layout` finds none outside `snapshot.py`.
- [x] 2.4 Mark the tests that need the playoffs: `tests/layout/test_next_week_final.py` (module), the Week page playoff control and accessibility rows (`next-week-playoffs` and any other page state that opens a playoff week in `controls.py`), and any other test the first run shows reading a playoff state. Verify: `python -X utf8 tools/layout_run.py --note "frozen data, first run"` passes in full; report its minutes against the 20-minute target. Any failure is fixed in the test's expectation or the page, never by a new baseline entry; list each fix in the review notes.
- [x] 2.5 Run the whole-site accessibility tests by name (`tests/layout/test_accessibility.py`) on both phases. Verify: they pass; a finding the frozen data newly shows is fixed in the page, not baselined.

## 3. The Structure Check in CI

- [x] 3.1 Write `tests/test_layout_snapshots.py::test_snapshots_match_the_code` (9.4.6.3, design decision 4): for each phase with a snapshot, run `layout-snapshot <phase> --check` and fail naming the phase, the file and up to 10 keys, with the rebuild command; skip with a message when the pinned commit is not in the local clone. Verify: it passes as is; adding a field to the week files' export in a scratch edit makes it fail with that message (then undo the edit).
- [x] 3.2 Change `.github/workflows/site.yml`: the unit job fetches the pinned commits by hash before its tests; the layout shards install Python, the package and the browsers but no longer build site data. Update `tests/test_workflows.py` for both. Verify: `tests/test_workflows.py` and `tests/test_layout_shards.py` pass.

## 4. Live Code from the Deployed Commit

- [x] 4.1 In `.github/workflows/site.yml`, give the deploy job `contents: write` and, after a successful publish, move `site-deployed` to the deployed commit. Write `tests/test_workflows.py::test_passing_deploy_moves_the_deployed_branch` (5.6.3.1) first. Verify: it fails before the workflow edit and passes after.
- [x] 4.2 Change `.github/workflows/refresh.yml` and `hot.yml` to run from a `site-deployed` checkout in `deployed/` with `deployed/data` linked to the root's `data/`, the commit step at the root, and the build cache's `site/data` path under `deployed/` (design decision 5). Write `tests/test_workflows.py::test_refresh_and_hot_runs_use_the_deployed_code` (5.6.3) first. Verify: it fails before the edit and passes after, and the rest of `tests/test_workflows.py` passes.
- [x] 4.3 Update `docs/refresh-modes.md` for the deployed-code rule, the `site-deployed` branch and the ungated workflow files, and redraw with `python -X utf8 tools/refresh_modes_diagram.py`. Verify: `tests/test_feature_docs.py` passes.

## 5. Docs and Requirements

- [x] 5.1 Write `docs/layout-check.md` (Code, Runs, Tests; Diagram; the phases and where their records come from; the snapshot command; the structure check; how to add or re-pin a phase; Keeping This Document Current) and `tools/layout_check_diagram.py`, and register them in `tests/test_feature_docs.py` with `tests/layout/conftest.py`, `tests/layout/snapshot.py`, `src/ffapp/layout_snapshot.py` and `tools/layout_run.py`. Verify: `tests/test_feature_docs.py` passes.
- [x] 5.2 Add "Season phase" and "Layout snapshot" to `openspec/glossary.md`. Verify: the entries are in alphabetical place, and `tests/test_requirements.py::test_glossary_entries_are_used` passes.
- [x] 5.3 Redo the standard reviews of `layout-checks` (new 9.4.6, 9.4.6.1, 9.4.6.2, 9.4.6.3) and `refresh-scheduling` (new 5.6.3, 5.6.3.1) in `openspec/inspection-checklist.md`, recording 1.4's reproducibility result; redraw with `python -X utf8 tools/requirements_diagram.py`. Verify: `python -X utf8 -m pytest tests/test_requirements.py -q` passes, and `openspec validate frozen-layout-test-data --strict` is valid.
- [x] 5.4 Run the unit tests (`python -X utf8 -m pytest tests -q --ignore=tests/layout`). Verify: they pass.

## 6. Push and Watch

- [ ] 6.1 When the owner asks to push (design Migration Plan steps 1 and 2): fetch; confirm the commit the live site runs (the live `version.json` fingerprint equals `python -m ffapp site-hash` of that commit's `site/`); create `site-deployed` there; then push the change. Verify: `site-deployed` exists on GitHub at that commit before the push lands.
- [ ] 6.2 Watch the Site deploy of the push. Verify: it passes, its run time is 20 minutes or less (record it in the `layout-checks` inspection row for 9.4.3.2), and `site-deployed` then points at the pushed commit.
- [ ] 6.3 Watch the next cold run and hot run. Verify: their logs show `ffapp` running from `deployed/` and the records committed at the root; the live `version.json` fingerprint matches `site-deployed`'s.
- [ ] 6.4 Show the gate holds (Migration Plan step 3, 5.6.3's demonstration): start a cold run by hand while a later push's Site deploy tests are still running. Verify: after that cold run the live `version.json` still carries the previous deploy's fingerprint, and the new one appears only after the deploy passes; record both times in the `refresh-scheduling` inspection row.

## 7. Post-Season and the Week-Apart Check

- [ ] 7.1 After week 17 is final in both leagues (2027-01-05 or later): `python -m ffapp layout-snapshot post-season --pin <the first data commit with status complete>`, mark any test that needs it, and run `python -X utf8 tools/layout_run.py`. Verify: the post-season archive exists, its `league.json` shows the season complete, and the layout check passes.
- [ ] 7.2 Run the full layout check again at least 7 days after 2.4's run with no code change between (9.4.6's demonstration). Verify: the same tests pass as in 2.4 (plus 7.1's); record both dates in `openspec/inspection-checklist.md`.

## Workflow follow-up

- Commit, push and archive with spec sync when the owner asks; fetch first, since the cold refresh commits `data/`.
- Preseason: capture with `python -m ffapp layout-snapshot preseason --pin <commit>` when the 2027 preseason begins (about August 2027); add it to the roadmap backlog.
