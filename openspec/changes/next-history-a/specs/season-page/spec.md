## MODIFIED Requirements

### Requirement: 1.6.14 Former Managers
In past seasons, a Manager no longer in the league SHALL appear in the grey former colour, the name linking to their History card.

**Rationale:** R5-SeasonStates, "Former Managers"; their History record arrived with next-history-a (owner, 2026-11-29: a card on History Overview with its own address).
**Traces to:** 1.6; 9.9.5; 4.14.5
**Verified by:** Test: `tests/layout/test_next_season.py::test_former_managers`

#### Scenario: A former Manager
- **WHEN** the dynasty Season page shows 2022, when KoPe17 was in the league
- **THEN** KoPe17's tick is the former grey and the name links to KoPe17's History card
