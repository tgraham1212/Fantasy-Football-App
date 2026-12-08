# Spec Delta

## ADDED Requirements

### Requirement: 3.3.9.3.1 Season roster rank
For each season, the roster WAR file SHALL record each Manager's rank by that season's total roster WAR among the Managers who held a roster that season, 1 for the highest.

**Rationale:** Board "Manager: Players tab": each season's heading in the WAR grid reads the roster's rank, such as "Roster 7th".
**Traces to:** 3.3.9.3
**Verified by:** Test: `tests/test_roster_war.py::test_season_roster_rank`

#### Scenario: Twelve rosters
- **WHEN** twelve Managers held a roster in 2025
- **THEN** their 2025 ranks run 1 to 12, the highest WAR first

#### Scenario: A Manager who joined later
- **WHEN** a Manager held no roster in 2022
- **THEN** that Manager has no 2022 rank
