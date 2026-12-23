## ADDED Requirements

### Requirement: 9.4.6 Frozen phase data
The layout check SHALL load every page from a checked-in layout snapshot of a named season phase, with the browser's clock set to that snapshot's time.

**Rationale:** Read from the live build, 10 tests failed once the regular season ended.
**Traces to:** 9.4; 10
**Verified by:** Test: `tests/test_layout_snapshots.py::test_site_copy_serves_the_snapshot`; Demonstration: the same result on two days a week apart, recorded in the inspection checklist

#### Scenario: Playoffs begin
- **WHEN** the live leagues move from week 14 to the playoffs and no code changes
- **THEN** the layout check gives the same result as the day before

#### Scenario: Data age on the page
- **WHEN** a page shows how long ago its data was made
- **THEN** it measures from the snapshot's time, not the machine's

### Requirement: 9.4.6.1 Phase named by each test
Each layout test SHALL run against the snapshot of the season phase it names, or the regular season's when it names none.

**Traces to:** 9.4.6
**Verified by:** Test: `tests/test_layout_snapshots.py::test_every_named_phase_has_a_snapshot`; Test: `tests/test_layout_snapshots.py::test_unnamed_tests_get_the_regular_season`

#### Scenario: Bracket test
- **WHEN** the championship bracket test names the playoffs
- **THEN** it is served the playoffs snapshot, in which week 15 is final and week 16 is next

#### Scenario: Phase with no snapshot
- **WHEN** a test names the post-season before that snapshot exists
- **THEN** the check fails naming the test and the missing phase

### Requirement: 9.4.6.2 Reproducible snapshot
Rebuilding a phase's snapshot from its pinned records SHALL write the same files, byte for byte, each time the same code runs it.

**Rationale:** A rebuild then changes only what the code changed, so its diff can be read.
**Traces to:** 9.4.6; 10
**Verified by:** Demonstration: each phase rebuilt twice with `python -m ffapp layout-snapshot <phase>` and compared, recorded in `openspec/inspection-checklist.md`

#### Scenario: Rebuild with no code change
- **WHEN** the regular-season snapshot is rebuilt twice from the same commit
- **THEN** the two copies are identical, the files' made-at times included

### Requirement: 9.4.6.3 Snapshot in step with the code
A unit test SHALL rebuild each phase's snapshot from its pinned records and fail, naming the phase, file and key, when a file's keys differ from those of the checked-in snapshot.

**Rationale:** A snapshot that lags the code would test the pages against data the site no longer writes.
**Traces to:** 9.4.6; 10
**Verified by:** Test: `tests/test_layout_snapshots.py::test_snapshots_match_the_code`

#### Scenario: New field in the week files
- **WHEN** a change adds a field to every week file and leaves the snapshots as they were
- **THEN** the unit test fails naming each phase, a week file, the new field and the command that rebuilds the snapshot

#### Scenario: Changed numbers only
- **WHEN** a change alters a calculation, so the values differ but every file keeps its keys
- **THEN** the unit test passes and the snapshots stay as they are
