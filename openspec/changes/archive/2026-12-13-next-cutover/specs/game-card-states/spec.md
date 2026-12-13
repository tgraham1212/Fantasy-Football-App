## MODIFIED Requirements

### Requirement: 2.10 Card states
Every game card SHALL be in exactly one of 11 states, F1, F2, C, L1, L2, P1, P2, O1, O2, O3 and PW, computed by the exporter and stored with the card.

**Rationale:** The glossary and `docs/games-page-states.md` name and define each state.
**Traces to:** 2
**Verified by:** Test: `tests/test_card_states.py::test_every_state`; Test: `tests/test_games_export.py::test_export_card_states_and_impact_key_players`

#### Scenario: One state per card
- **WHEN** the week is exported
- **THEN** every card carries exactly one of the 11 states


### Requirement: 2.10.3 Real lineups decide
States SHALL be computed from the Managers' real starters and bench, so switching between the Model and Actual views never changes a card's state.

**Traces to:** 2.10
**Verified by:** Test: `tests/test_card_states.py::test_model_picks_play_no_part`

#### Scenario: Model pick playing
- **WHEN** a Player in the Model lineup but on the Manager's bench is the only one playing
- **THEN** the card is in L2, not L1, in both views
