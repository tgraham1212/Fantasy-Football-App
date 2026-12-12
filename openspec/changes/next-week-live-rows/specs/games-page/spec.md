# Spec Delta

## ADDED Requirements

### Requirement: 2.2.3 Kickoff ranges in the live week file
Each game of the live week's file SHALL carry its kickoff score ranges from the pre-kickoff baseline, in the order of the game's teams.

**Rationale:** The pages read the file, not the baseline; a finished week's file already carries the ranges of the Forecast of record.
**Traces to:** 2.2; 2.9.5.2
**Verified by:** Test: `tests/test_games_export.py::test_live_week_carries_the_kickoff_ranges`

#### Scenario: Live game
- **WHEN** the live week's file is written
- **THEN** each game carries the kickoff ranges beside its live ranges, and a week that has not started carries none
