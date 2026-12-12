# Spec Delta

## ADDED Requirements

### Requirement: 2.11.5 Game clock on bench rows
In the current week's file, each bench row of a Player whose game is in progress SHALL carry the quarter and clock of his game, as the starter rows do.

**Rationale:** The Week page shows the clock for bench and taxi Players too (2.12.2.4) and reads only the file.
**Traces to:** 2.11; 2.11.1
**Verified by:** Test: `tests/test_games_export.py::test_bench_rows_carry_the_game_clock`

#### Scenario: Bench Player in the third quarter
- **WHEN** a bench Player's game is in the third quarter with 4:12 left
- **THEN** his bench row carries "Q3 4:12", and a bench Player yet to play carries no clock
