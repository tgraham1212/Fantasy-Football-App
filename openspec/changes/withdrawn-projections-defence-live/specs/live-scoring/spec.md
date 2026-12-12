# Spec Delta

## ADDED Requirements

### Requirement: 1.1.12.5.2 Defence's points-allowed credit
For a defence whose game is in progress, the in-progress score SHALL use its projection less the points-allowed credit now on the board, the credit read from the league's scoring settings for the opponent's score so far.

**Rationale:** A defence starts with the credit for 0 points allowed and loses it as points are allowed; adding the whole projection counts it twice.
**Traces to:** 1.1.12.5; 6.3.4
**Verified by:** Test: `tests/test_live_scoring.py::test_defence_credit_at_kickoff_and_half_time`

#### Scenario: Kickoff
- **WHEN** a defence projected for 7.0 kicks off with 10.0 points so far, the opponent on 0 and the league's value for 0 allowed at 10
- **THEN** its expected final is 7.0 within 0.05, before the mean miss

#### Scenario: Half time
- **WHEN** the same defence has 6.0 points at half time, the opponent on 10 and the league's value for 7 to 13 allowed at 4
- **THEN** its expected final is 6.0 + 0.5 × (7.0 − 4) = 7.5 within 0.05, before the mean miss

#### Scenario: Another league's values
- **WHEN** a league's value for 0 allowed is 5
- **THEN** the credit at kickoff is 5
