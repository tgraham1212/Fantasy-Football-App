# Spec Delta

## ADDED Requirements

### Requirement: 1.1.9.5 Losers bracket winner
A Forecast SHALL report, for each team, the share of runs in which it wins the losers bracket, the toilet bowl champion in a toilet-bowl league.

**Rationale:** Season's seed table leads with the TB Title in a toilet-bowl league (owner 2026-11-29); the runs already play the losers bracket.
**Traces to:** 1.1.9; 1.6.5.1
**Verified by:** Test: `tests/test_simulate.py::test_outcome_rates_sum_correctly`

#### Scenario: One winner per run
- **WHEN** a Forecast is made for a 12-team league
- **THEN** the teams' losers bracket winner shares add to 1 within 0.01, and no team's share exceeds its losers bracket share
