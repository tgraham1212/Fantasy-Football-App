# Spec Delta

## MODIFIED Requirements

### Requirement: 4.5.7.1 Nemesis as rival
In a league without a rivals table, the rival SHALL be the nemesis: the opponent with the worst head-to-head record against the Manager over at least 5 games, ties broken by the larger points deficit, or "–" when none has 5 games.

**Rationale:** Owner decision 2026-12-08: 5 games before a pairing can be the rival, the favourite or the toughest opponent. It was 4.
**Traces to:** 4.5.7
**Verified by:** Test: `tests/test_managers.py::test_nemesis_needs_five_games_and_breaks_ties_by_deficit`

#### Scenario: Dynasty nemesis
- **WHEN** a dynasty Manager is 1-5 against one opponent and no worse against any other with 5 or more games
- **THEN** that opponent is the rival

#### Scenario: Four games
- **WHEN** a Manager is 0-4 against one opponent and has met no opponent 5 times
- **THEN** the rival reads "–"
