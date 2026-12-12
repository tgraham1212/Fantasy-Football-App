# Spec Delta

## ADDED Requirements

### Requirement: 6.3.6 Withdrawn Projection marked
When the source returns a Player's row for a week without a points total and a Projection is stored for him, the system SHALL keep the stored Projection and mark it withdrawn with the time of the refresh.

**Rationale:** Sleeper removes the total when a Player is ruled out. Measured 2026-12-11: 343 withdrawn in weeks 10 to 14, 325 of whom did not play.
**Traces to:** 6.3; 6.3.1
**Verified by:** Test: `tests/test_projections.py::test_row_without_a_total_marks_the_stored_projection`

#### Scenario: Ruled out on Saturday
- **WHEN** a Player's stored week-12 Projection is 8.4 points and Saturday's refresh returns his row with no points total
- **THEN** his stored stat line is unchanged and the record is marked withdrawn with the refresh time

### Requirement: 6.3.6.1 Withdrawn counts as zero
A Projection marked withdrawn SHALL count as 0 projected points.

**Rationale:** A ruled-out Player scores nothing; the old total would raise his team's Forecast.
**Traces to:** 6.3.6; 6.3.4
**Verified by:** Test: `tests/test_scoring.py::test_withdrawn_projection_counts_as_zero`

#### Scenario: Lineup pick
- **WHEN** a roster holds a withdrawn wide receiver whose last total was 13.6 and another projected for 6.0
- **THEN** the model's lineup starts the Player projected for 6.0

### Requirement: 6.3.6.2 Total returned again
When the source returns a points total for a Player whose Projection is marked withdrawn, the system SHALL store that Projection and clear the mark.

**Rationale:** A Player listed as out can be made active again before kickoff.
**Traces to:** 6.3.6; 6.3.1
**Verified by:** Test: `tests/test_projections.py::test_total_returned_again_clears_the_mark`

#### Scenario: Active again
- **WHEN** a withdrawn Player's row comes back on Sunday morning with a total of 7.2
- **THEN** his stored Projection is 7.2 points and carries no mark

### Requirement: 6.3.6.3 Withdrawn Player who played
A withdrawn mark on a Player who recorded a game that week SHALL be cleared when his stats for the week are stored.

**Rationale:** 18 of the 343 played; the stats file is the evidence that the mark was wrong.
**Traces to:** 6.3.6; 6.4
**Verified by:** Test: `tests/test_projections.py::test_mark_cleared_for_a_player_who_played`

#### Scenario: Played after all
- **WHEN** a Player marked withdrawn in week 12 has a week-12 stat row with a game played
- **THEN** his week-12 Projection carries no mark and counts at its stored total
