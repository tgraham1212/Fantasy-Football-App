## MODIFIED Requirements

### Requirement: 2.9 Win probability added
For each starter with an actual score, the system SHALL compute his win probability added: his team's probability of winning with his projection replaced by his score, minus that probability with his projection, every other Player at his projection.

**Traces to:** 2
**Verified by:** Test: `tests/test_wpa.py::test_spec_example_big_game`; Test: `tests/test_wpa.py::test_dud_is_negative_and_a_projection_hit_is_near_zero`

#### Scenario: Big game
- **WHEN** a team's pre-kickoff margin is +4 with a spread of 24 and a starter projected for 10 scores 25
- **THEN** his win probability added is +22 points (±2)

#### Scenario: Dud
- **WHEN** the same starter scores 2
- **THEN** his win probability added is below -10 points


### Requirement: 2.9.6.1 Every starter in a finished week
In a finished week's Actual view, every starter with a score SHALL carry his win probability added.

**Traces to:** 2.9.6
**Verified by:** Test: `tests/test_wpa.py::test_finished_week_actual_view_has_every_starters_wpa`

#### Scenario: Week that was live during a refresh
- **WHEN** week 11 was live during refreshes and is now final
- **THEN** all 8 starters of each dynasty team in its Actual view carry a win probability added
