# Spec Delta

## ADDED Requirements

### Requirement: 2.9.5.2 Baseline keeps the kickoff ranges
The pre-kickoff baseline of a live week SHALL keep each game's kickoff score ranges beside its margin.

**Rationale:** The ranges come from the same provisional Forecast as the margin and were thrown away; the Week page shows them once starters finish (2.12.2.8).
**Traces to:** 2.9.5
**Verified by:** Test: `tests/test_wpa.py::test_live_baseline_keeps_the_kickoff_ranges`

#### Scenario: Live week
- **WHEN** the baseline of a live week is built
- **THEN** each game holds the two teams' score ranges of the provisional pre-kickoff Forecast, in the game's team order
