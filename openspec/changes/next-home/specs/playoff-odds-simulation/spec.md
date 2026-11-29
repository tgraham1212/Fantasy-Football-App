# Spec Delta

## ADDED Requirements

### Requirement: 1.1.9.4 What each game is worth
For each team's next unplayed regular-season game, a Forecast SHALL report the team's Playoff Forecast in the runs where it wins that game and in the runs where it loses it, leaving out tied runs.

**Rationale:** Home shows what each game is worth before a week starts (board R3-Home note; owner 2026-11-29). The figures come from the Forecast's own runs, so they agree with its Playoff Forecast.
**Traces to:** 1.1.9; 2.14.2.1
**Verified by:** Test: `tests/test_simulate.py::test_game_stakes`

#### Scenario: A bubble team
- **WHEN** a Forecast made after week 12 gives tg1212 a 20% win probability against khar432 in week 13
- **THEN** it reports tg1212's Playoff Forecast over the runs tg1212 wins and over the runs tg1212 loses, and the two, weighted by those runs' shares, give tg1212's Playoff Forecast within 0.001 when no run is tied

### Requirement: 1.1.9.4.1 Too few runs on one side
When fewer than 200 runs fall on one side of a game, the Forecast SHALL report that side's figure as empty.

**Rationale:** A share of fewer than 200 runs moves by more than 3 points between Forecasts (binomial standard error above 0.035 at 50%), which would read as a real change.
**Traces to:** 1.1.9.4
**Verified by:** Test: `tests/test_simulate.py::test_game_stakes_small_side`

#### Scenario: A heavy favourite
- **WHEN** a team wins its next game in 9,900 of 10,000 runs
- **THEN** its Playoff Forecast with a win is reported and its figure with a loss is empty
