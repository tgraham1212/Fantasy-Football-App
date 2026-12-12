# Spec Delta

## ADDED Requirements

### Requirement: 5.2.5 Hot run reads the week's stats
Each hot run SHALL read the current week's stat lines from the stats source and build its bundle's game cards with them.

**Rationale:** Stat lines refresh with the scores; the cold run alone would leave them up to 15 minutes behind (measured 2026-12-11: Sleeper's stats move during a game).
**Traces to:** 5.2; 6.4
**Verified by:** Test: `tests/test_hot.py::test_hot_run_reads_the_weeks_stats`

#### Scenario: Catch between cold runs
- **WHEN** a receiver's second reception reaches the stats source after the last cold run
- **THEN** the next hot run's bundle carries 2 receptions on his row

### Requirement: 5.2.5.1 Stats source down
When the stats source fails or returns no rows during a hot run, the run SHALL write its bundle with the stat lines of the stats last stored.

**Rationale:** Scores and the Forecast matter more than stat lines; one failed call must not stop them.
**Traces to:** 5.2.5; 5.2.3
**Verified by:** Test: `tests/test_hot.py::test_hot_run_survives_a_stats_failure`

#### Scenario: Stats call times out
- **WHEN** the stats call times out during a hot run
- **THEN** the run writes its bundle with this run's scores and the stat lines from the last cold run
