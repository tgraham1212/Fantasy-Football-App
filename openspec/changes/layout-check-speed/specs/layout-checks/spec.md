# Spec Delta

## ADDED Requirements

### Requirement: 9.4.3.2 Code-push run within 20 minutes
The code-push test run, from the start of its first test job to the end of its last, SHALL take 20 minutes or less.

**Rationale:** A longer run delays every code deploy, and every tab of the redesign adds browser tests.
**Traces to:** 9.4.3; 10
**Verified by:** Demonstration: the Actions run time of the first code push after the change, recorded in `openspec/inspection-checklist.md`

#### Scenario: A push with many new browser tests
- **WHEN** a push adds 100 layout tests and the slowest shard reaches 22 minutes
- **THEN** the run is over budget, and adding a shard to the matrix brings it back within 20 minutes

### Requirement: 9.4.3.3 Every layout test in exactly one shard
The layout check SHALL run every layout test exactly once per code push, whether split into shards or run whole with no shard set.

**Traces to:** 9.4.3
**Verified by:** Test: `tests/test_layout_shards.py::test_shards_cover_every_test_once`; Test: `tests/test_workflows.py::test_site_tests_run_every_layout_shard`

#### Scenario: Four shards
- **WHEN** the layout check runs as shards 1/4 to 4/4
- **THEN** each layout test runs in exactly one of them, and none is left out

#### Scenario: Run on a laptop
- **WHEN** a developer runs `pytest` without `LAYOUT_SHARD`
- **THEN** every layout test runs, as before
