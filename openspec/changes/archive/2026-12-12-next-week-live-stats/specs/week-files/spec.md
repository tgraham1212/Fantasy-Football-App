# Spec Delta

## ADDED Requirements

### Requirement: 2.11.6 Stat line on rows
Each starter and bench-group row of a Player whose game is in progress or over SHALL carry his stat line: every stat the league scores of which he has an amount other than 0, bonuses left out, in one fixed order.

**Rationale:** Owner 2026-12-11: scoring stats only, none at 0, no bonuses.
**Traces to:** 2.11; 6.4.3
**Verified by:** Test: `tests/test_stat_lines.py::test_line_holds_scoring_stats_only`; Test: `tests/test_games_export.py::test_rows_carry_the_stat_line`

#### Scenario: Receiver
- **WHEN** a receiver has 9 targets, 2 receptions, 14 receiving yards and 56 snaps, in a league that scores receptions and receiving yards
- **THEN** his line is 2 receptions and 14 receiving yards

#### Scenario: Bonus left out
- **WHEN** a receiver has 172 receiving yards in the league that scores a 100-yard bonus
- **THEN** his line carries 172 receiving yards and no bonus

#### Scenario: Stat scored in one league only
- **WHEN** a kicker has 112 field goal yards and 3 extra points
- **THEN** his redraft line is 112 field goal yards and 3 extra points

#### Scenario: Player yet to play
- **WHEN** a Player's game has not kicked off
- **THEN** his row carries no stat line

### Requirement: 2.11.6.1 Points allowed on a defence's line
The stat line of a defence SHALL carry the points it has allowed, 0 included, wherever the league scores points allowed.

**Rationale:** The league scores points allowed by bracket; the bracket alone ("7 to 13") reads worse than the number.
**Traces to:** 2.11.6
**Verified by:** Test: `tests/test_stat_lines.py::test_defence_line_carries_points_allowed`

#### Scenario: Seven allowed
- **WHEN** a defence has 2 sacks, 1 interception and has allowed 7 points
- **THEN** its line is 2 sacks, 1 interception and 7 points allowed

#### Scenario: Shutout so far
- **WHEN** a defence in progress has allowed 0 points and has no other scoring stat
- **THEN** its line is 0 points allowed

### Requirement: 2.11.6.2 Stat line agrees with the points
For a Player whose game is over, the points of the stats on his line plus his bonuses under the league's scoring SHALL equal the points on his row to within 0.05.

**Rationale:** Sleeper's own total is the independent check that the line is complete; the week 14 Thursday game agreed for 12 of 12 Players once final.
**Traces to:** 2.11.6; 6.4.3
**Verified by:** Test: `tests/test_stat_lines.py::test_final_lines_agree_with_the_points`

#### Scenario: Finished starter
- **WHEN** a finished starter's row shows 19.3 points
- **THEN** the stats on his line, scored by the league's settings with his bonuses added, total between 19.25 and 19.35

### Requirement: 2.11.7 Live Projection on starter rows
Each starter row of a Player in progress SHALL carry his live Projection, rounded to 0.01: his points so far plus the share of his game left times his pregame Projection, a defence's less its points-allowed credit (1.1.12.5.2).

**Rationale:** Owner 2026-12-11: a Projection that follows the game.
**Traces to:** 2.11; 1.1.12.5.1
**Verified by:** Test: `tests/test_games_export.py::test_starter_in_progress_carries_the_live_projection`

#### Scenario: Half time
- **WHEN** a starter projected at 19.4 has 14.3 points with half of his game left
- **THEN** his row carries a live Projection of 24.0

#### Scenario: Defence in progress
- **WHEN** a defence projected at 9.2 with a credit of 4 on the board has 8.0 points with half of its game left
- **THEN** its row carries a live Projection of 10.6

#### Scenario: Finished starter
- **WHEN** a starter's game is over
- **THEN** his row carries no live Projection
