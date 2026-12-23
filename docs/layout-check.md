# How the Layout Check Gets Its Data

The layout check (`tests/layout`) opens every page of the site in real browsers at each phone and desktop
width, and checks the layout, the controls and accessibility (WCAG 2.2 AA with axe-core). A page shows
different things in different parts of the season: Forecasts in the regular season, a bracket in the
playoffs. So the check never reads the live build. Each test names a season phase and is served a frozen,
checked-in copy of that phase's site data, built from records pinned at one commit with the clock fixed at
one moment. The check then gives the same answer on any day (layout-checks 9.4.6).

- **Code:** `tests/layout/snapshot.py` (the phases, the snapshot data and site copies a test reads),
  `tests/layout/conftest.py` (the phase of each test, one local server per phase, the frozen browser
  clock), `src/ffapp/layout_snapshot.py` (the `layout-snapshot` command), `src/ffapp/clock.py` (the fixed
  clock of a build), `tools/layout_run.py` (the local runner, in parallel shards).
- **Runs:** `python -m ffapp layout-snapshot <phase>` writes a snapshot; `--pin <commit>` first pins a
  phase to new records; `--check` compares a snapshot with today's code. In CI the Site deploy
  (`.github/workflows/site.yml`) runs the check in 8 shards and the structure check in its unit job.
  Locally: `python -X utf8 tools/layout_run.py`.
- **Tests:** `tests/test_layout_snapshots.py` (the archive repeats byte for byte, every named phase has a
  snapshot, the served site is exactly the snapshot, the snapshots match the code), `tests/test_clock.py`
  (a fixed clock reaches every stamp a build writes), `tests/test_workflows.py` (the shards build no site
  data).

## Diagram

![How the layout check gets its data: pinned records, the frozen build, the archive, the served copy and the checks that read it](images/layout-check/diagram.svg)

Read it left to right. A solid box is kept in git. A dashed box is made during a run and thrown away.

Redraw it after changing a phase, the snapshot command, what the check serves or where the check runs
with `python -X utf8 tools/layout_check_diagram.py`. Its wording must match this document.

## 1. The Phases

A season phase is the part of the season the stored records show. Only the records decide it: each
league's `league.json` (status, playoff start week, last scored week) and its matchups. The clock is fixed
to the moment just after the records' commit, so "today" in the pages agrees with them.

| Phase | Records commit | Fixed time (UTC) | What the pages show | Tests that name it |
|---|---|---|---|---|
| `regular-season` | `ddb3a920` | 2026-12-13 15:34:29 | Week 14 current, Forecasts as of week 13 | Every test that names no phase |
| `playoffs` | `c03de69d` | 2026-12-23 14:52:42 | Week 15 scored, week 16 current, the bracket with seeds and byes | `tests/layout/test_next_week_final.py`; the `next-week-playoffs` page state |
| `post-season` | pending | | The finished season | Pinned after week 17 is final (2027-01-05 or later) |
| `preseason` | pending | | The new season before week 1 | Pinned when the 2027 preseason begins (about August 2027); no earlier preseason records were stored |

The commits and times are in `tests/layout/snapshots/phases.json`, with a note on each.

A test names its phase with `@pytest.mark.phase("playoffs")`, or a whole module with
`pytestmark = pytest.mark.phase("playoffs")`. A test that opens a page state from
`tests/layout/controls.py` takes that state's phase (`View.phase`). A test that names none runs against
`regular-season`. A phase with no snapshot fails the test, naming the test and the phase.

## 2. Where It Is Stored

| What | Where | Kept |
|---|---|---|
| The pinned records | git history: `data/` at each phase's commit | For good: records are never rewritten |
| Each phase's commit, fixed time and note | `tests/layout/snapshots/phases.json` | In git |
| Each phase's site data | `tests/layout/snapshots/<phase>.tar.gz`, about 5 MB, 2,400 files | In git; replaced only by a rebuild |
| The served copies | A temporary folder per test session | Deleted when the session ends |

`site/data` (the live build) is not read at all: the check starts with it deleted.

## 3. How a Snapshot Is Made

`python -m ffapp layout-snapshot <phase>`:

1. **Extract the records:** `git archive <commit> data` into a temporary folder.
2. **Build:** `python -m ffapp build` on those records, with the clock fixed to the phase's time
   (`FFAPP_NOW`, read by `src/ffapp/clock.py`) and the simulation's seed derived from league, season and
   week as always. Every `generated_at`, `built_at` and `made_at` stamp takes the fixed time.
3. **Archive:** a tar.gz with names sorted, times zeroed and a fixed owner, so the same files always give
   the same bytes (9.4.6.2). Building each phase twice on 2026-12-23 gave identical archives.

A build takes about 1.5 minutes a phase.

## 4. What the Check Serves

For each test the check copies the site code (`site/` without `site/data`), lays the test's phase snapshot
over it as `site/data`, and stamps it as a deploy does (`python -m ffapp stamp-site`). Each phase gets its
own copy and its own local server, started the first time a test needs it. Every browser page and context
has its clock fixed to the phase's time, so "today", "this week" and "N minutes ago" agree with the data.

## 5. The Structure Check

A snapshot is frozen but the code is not. `python -m ffapp layout-snapshot <phase> --check` builds the
phase's pinned records with today's code and compares the result with the snapshot: the files, and in each
JSON file the set of key paths with list positions folded (`games[].teams[].seed`). Values are not
compared, so a changed calculation does not need a new snapshot. A new or removed field, or a new or
removed file, does. The failure names the phase, the file and up to 10 keys, and the command that rebuilds
the snapshot (9.4.6.3).

`tests/test_layout_snapshots.py::test_snapshots_match_the_code` runs it for every phase. In CI the unit job
fetches the pinned commits by hash first; on a clone without them the test skips and says which commits
are missing.

## 6. Adding or Re-Pinning a Phase

1. Find the first data commit that shows the phase: `git log --format="%h %cI %s" -- data/leagues`.
2. `python -m ffapp layout-snapshot <phase> --pin <commit> --note "<what it shows>"` pins it (records the
   commit and its time) and builds the archive.
3. Mark the tests that need it (section 1), then run `python -X utf8 tools/layout_run.py`.
4. Rebuild the archive after any change that the structure check reports: `python -m ffapp
   layout-snapshot <phase>`. Commit the archive with the code change that caused it.

## Where It Runs

The Site deploy runs the unit tests (with the structure check) and the 8 layout shards side by side; the
shards install the browsers but build no site data. The deploy runs only when both pass, and its last step
moves the `site-deployed` branch to the published commit. The cold and hot runs run that commit's code
([refresh-modes.md](refresh-modes.md), "Which Code Runs"), so code reaches the live site only through a
passing layout check.

## Keeping This Document Current

- Change this document and the diagram's generator together whenever a phase is added or re-pinned, the
  snapshot command or what the check serves changes, or the check moves to another workflow.
- `tests/test_layout_snapshots.py` fails when a named phase has no snapshot, when the served data is not
  exactly the snapshot, or when a snapshot's structure no longer matches the code.
