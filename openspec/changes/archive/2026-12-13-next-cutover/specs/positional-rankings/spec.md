## MODIFIED Requirements

### Requirement: 3.4 Points per game
A Player's points per game SHALL be his actual points in the regular-season weeks he played plus his projected points for the regular-season weeks not yet final, divided by the number of those played and projected weeks.

**Rationale:** Calculations.txt section 17.
**Traces to:** 3
**Verified by:** Test: `tests/test_positions.py::test_points_per_game_blends_actual_and_projected`

#### Scenario: Mid-season blend
- **WHEN** a receiver has 120 points in 8 played weeks after week 10, and projections of 14, 12, 0 (bye) and 13 for weeks 11 to 14
- **THEN** his points per game is (120 + 14 + 12 + 13) / (8 + 3) = 14.45


### Requirement: 3.4.6 Roster used
Each team's Players SHALL be its final roster for a completed season and its current roster for the season in progress.

**Traces to:** 3.4
**Verified by:** Test: `tests/test_positions.py::test_completed_season_uses_actual_points_and_no_injury_flags`; Test: `tests/test_positions.py::test_roster_flags_and_owners`

#### Scenario: Completed season
- **WHEN** positional rankings are built for redraft 2025
- **THEN** each team lists its end-of-season 2025 roster, including anyone added during the playoffs


### Requirement: 3.4.6.1 Taxi and reserve marked
Players on the taxi squad and on reserve SHALL be included and marked as taxi or reserve.

**Traces to:** 3.4.6
**Verified by:** Test: `tests/test_positions.py::test_roster_flags_and_owners`

#### Scenario: Season in progress
- **WHEN** positional rankings are built for dynasty 2026 in week 11
- **THEN** taxi Players are listed and marked as taxi


### Requirement: 3.4.7 Injury flag
For the season in progress, a Player whose latest stored status is on the shared out-status list SHALL be flagged as injured, with that status recorded.

**Traces to:** 3.4
**Verified by:** Test: `tests/test_positions.py::test_roster_flags_and_owners`

#### Scenario: Doubtful
- **WHEN** a tight end's latest stored status is Doubtful
- **THEN** he is flagged as injured with status Doubtful

#### Scenario: Questionable
- **WHEN** a receiver's latest stored status is Questionable
- **THEN** he is not flagged and carries no status


### Requirement: 3.4.8 Replacement level carried
Each league-season's rankings SHALL carry, per position, the replacement level from that league-season's WAR file, or none when the file is missing.

**Traces to:** 3.4; 3.3.4.1
**Verified by:** Test: `tests/test_positions.py::test_replacement_level_from_war_or_none`

#### Scenario: WAR present
- **WHEN** the redraft 2025 WAR file gives an RB replacement level of 7.94
- **THEN** the rankings carry 7.94 for RB

#### Scenario: WAR missing
- **WHEN** a league-season has no WAR file
- **THEN** the rankings are written without replacement levels and nothing fails


### Requirement: 3.4.9 Fixed axis range
A position's axis range SHALL be the same in every season of a league, covering about 99% of all its seasons' points-per-game values, rounded outward to multiples of 5, and including zero and the highest replacement level.

**Traces to:** 3.4
**Verified by:** Test: `tests/test_positions.py::test_axis_is_shared_across_seasons_and_ignores_outliers`

#### Scenario: Outlier outside the range
- **WHEN** one kicker averaged 31 points from a single game and nearly every other kicker season is under 15
- **THEN** the K axis is 0 to 15


### Requirement: 3.4.10 Positional rankings exported
The export SHALL write, per league, one positional rankings file per stored season and an index listing the seasons and the current one.

**Traces to:** 3.4
**Verified by:** Test: `tests/test_export.py::test_export_writes_positional_rankings`; Test: `tests/test_positions.py::test_export_payload_has_axis_in_every_season_and_an_index`

#### Scenario: Files per season
- **WHEN** the export runs with redraft data stored for 2021 to 2026
- **THEN** six redraft files and one index are written, the index naming 2026 as current
