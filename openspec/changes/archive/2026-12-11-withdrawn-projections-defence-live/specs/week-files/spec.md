# Spec Delta

## ADDED Requirements

### Requirement: 2.11.4 Out mark on rows
Each starter row and bench row of a Player whose Projection for the week is marked withdrawn SHALL carry an out mark.

**Rationale:** The pages show "Out" from the file; they do not read the Projection store.
**Traces to:** 2.11; 6.3.6
**Verified by:** Test: `tests/test_games_export.py::test_rows_carry_the_out_mark`

#### Scenario: Bench Player ruled out
- **WHEN** a bench Player's week-14 Projection is marked withdrawn
- **THEN** his bench row carries the out mark and a Projection of 0
