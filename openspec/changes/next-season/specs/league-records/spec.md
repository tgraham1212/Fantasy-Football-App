# Spec Delta

## ADDED Requirements

### Requirement: 4.8.7 Season bests
For each stored season, the league records file SHALL give the season's best entry in each weekly record and in the Player best game, overall and at each position the season's lineup starts, each marked when it is also the league record.

**Rationale:** Season lists every season's team and Player records under its league records (owner 2026-11-29); the all-time lists keep only the top 25.
**Traces to:** 4.8; 1.6.12.3
**Verified by:** Test: `tests/test_league_records.py::test_season_bests`

#### Scenario: Redraft 2024
- **WHEN** `python -m ffapp build` runs
- **THEN** the redraft file's 2024 season bests hold the highest team score, 171.72 by jrizzo15 in week 6, and the best WR game, Ja'Marr Chase's 49.9, marked as the league record
