# Spec Delta

## ADDED Requirements

### Requirement: 2.9.3.1 Defence in progress
A defence whose game is in progress SHALL use, as its score, its points so far plus the share left times its projection less the points-allowed credit of 1.1.12.5.2.

**Rationale:** Measured 2026-12-11, dynasty week 13: twelve defences showed a mean of +10.6 percentage points at kickoff with nothing played.
**Traces to:** 2.9.3; 1.1.12.5.2
**Verified by:** Test: `tests/test_wpa.py::test_defence_at_kickoff_adds_nothing`

#### Scenario: Kickoff
- **WHEN** a defence projected for 7.0 has just kicked off with 10.0 points and the opponent on 0
- **THEN** its win probability added is 0 within 0.001
