## MODIFIED Requirements

### Requirement: 2.13.3.1 Costliest Player without win probability added
The Costliest Player award SHALL be left out of a week where no starter has a win probability added value.

**Traces to:** 2.13.3
**Verified by:** Test: `tests/test_recap.py::test_costliest_player_needs_wpa`

#### Scenario: No values
- **WHEN** no starter of the week has a win probability added value
- **THEN** the recap holds five awards and no Costliest Player
