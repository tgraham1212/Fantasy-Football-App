# Spec Delta

## ADDED Requirements

### Requirement: 2.12.6.1.4 Meaningful bracket games
The bracket SHALL leave out the championship bracket's 5th place game and the toilet bowl's 3rd and 5th place games, keeping every consolation game.

**Rationale:** Meaningful games only (owner 2026-11-29); the same rule as the league records' meaningful games (4.8.1).
**Traces to:** 2.12.6.1; 4.8.1
**Verified by:** Test: `tests/layout/test_next_season.py::test_past_bracket`

#### Scenario: Dynasty 2024
- **WHEN** the 2024 bracket is drawn
- **THEN** its championship semifinal column holds the two semifinals and no 5th place game, and its consolation bracket keeps its 5th place game

### Requirement: 2.12.6.1.5 First-round byes
In each bracket's first round, seed 1's bye SHALL sit above the games and seed 2's bye below them.

**Rationale:** Seed 1 meets the lowest seed left and seed 2 the other; the byes frame the round (owner 2026-11-29).
**Traces to:** 2.12.6.1
**Verified by:** Test: `tests/layout/test_next_season.py::test_past_bracket`

#### Scenario: Quarterfinals
- **WHEN** a bracket's first round is drawn
- **THEN** the round reads seed 1's bye, the 4 v 5 and 3 v 6 games, then seed 2's bye

### Requirement: 2.12.6.1.6 Third place and toilet bowl marks
The bracket SHALL mark the 3rd place game's winner in bronze and, in a toilet-bowl league, the toilet bowl final's lower scorer as the toilet bowl winner.

**Rationale:** Bronze marks 3rd (colour roles); in a toilet bowl the lower scorer advances, so its final's lower scorer finishes last (owner 2026-11-29).
**Traces to:** 2.12.6.1; 9.9.4
**Verified by:** Test: `tests/layout/test_next_season.py::test_past_bracket`

#### Scenario: Redraft 2024
- **WHEN** kjern17 beats micaelaconnors 137.4 to 117.6 for 3rd and TateFM scores 78.4 to shanhynes's 118.2 in the toilet bowl final
- **THEN** kjern17's bracket row is bronze with "3rd Place" and TateFM's carries "Toilet Bowl"
