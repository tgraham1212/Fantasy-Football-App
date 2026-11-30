# Spec Delta

## ADDED Requirements

### Requirement: 4.10.5 Final playoff bracket per season
For each season whose championship final is played, the strength of schedule file SHALL hold that season's playoff games, each with its bracket, round, place, seeds, both teams' points and the winner.

**Rationale:** The Season page draws every season's final bracket (owner 2026-11-29); the brackets and scores are stored per season.
**Traces to:** 4.10; 1.6.12.2
**Verified by:** Test: `tests/test_schedule_strength.py::test_season_bracket`

#### Scenario: Dynasty 2024
- **WHEN** `python -m ffapp build` runs with the 2024 dynasty season stored
- **THEN** the 2024 entry holds the championship games of weeks 15 to 17 with seeds, both teams' points and winners, the final marked place 1, and the consolation games marked as the losers bracket

#### Scenario: Season in progress
- **WHEN** the 2026 final has not been played
- **THEN** the 2026 entry holds no playoff games
