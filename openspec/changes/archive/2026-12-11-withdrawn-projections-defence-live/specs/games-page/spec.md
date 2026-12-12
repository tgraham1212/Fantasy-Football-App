# Spec Delta

## ADDED Requirements

### Requirement: 2.1.16.4 Ruled-out Player
A Player row that carries the out mark, for a game that has not kicked off, SHALL show "Out" in place of the projection.

**Rationale:** The classic page reads the same week files; both pages say the same thing.
**Traces to:** 2.1.16; 2.11.4
**Verified by:** Test: `tests/layout/test_games_page.py::test_ruled_out_player_shows_out`

#### Scenario: Starter ruled out
- **WHEN** a starter's row carries the out mark before his kickoff
- **THEN** the row reads "Out" in the points column and holds no projection
