# Spec Delta

## ADDED Requirements

### Requirement: 2.12.2.3 Ruled-out Player
In the game view, a starter, bench or taxi Player who carries the out mark and whose game has not kicked off SHALL show "Out" in place of his Projection.

**Rationale:** Owner decision 2026-12-11: "Out" tells a visitor more than a Projection of 0.
**Traces to:** 2.12.2; 2.11.4
**Verified by:** Test: `tests/layout/test_next_week.py::test_ruled_out_player_shows_out`

#### Scenario: Starter ruled out on Saturday
- **WHEN** a Sunday starter carries the out mark on Saturday
- **THEN** his row reads "Out" where the Projection stands for the other starters, and holds no number
