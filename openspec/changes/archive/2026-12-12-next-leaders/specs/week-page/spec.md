# Spec Delta

## ADDED Requirements

### Requirement: 2.12.7.6 Top Players
At 1000 px and wider the recap SHALL show beside the season table the week's top 3 Players at each position of the league's leaders file, each with his points and his Manager's name, followed by "Bench" for a Player not started, or "Free agent".

**Rationale:** Owner 2026-12-12 (Design Pass Mockup): all Players, beside the table, benched and free agent Players tagged.
**Traces to:** 2.12.7; 6.4.3.1; 6.4.3.1.3
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_top_players`

#### Scenario: Week 13
- **WHEN** a visitor opens week 13 of the redraft league at 1280 px
- **THEN** a list beside the season table holds 3 Players each for QB, RB, WR, TE, K and DEF, each with points and a Manager's name, Bench or Free agent

### Requirement: 2.12.7.6.1 Top Players below 1000 px
Below 1000 px the recap SHALL show the top Players of 2.12.7.6 under the season table.

**Rationale:** Beside a table that already scrolls, a rail would leave no room on a phone.
**Traces to:** 2.12.7.6
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_top_players`

#### Scenario: 390 px
- **WHEN** a visitor opens week 13 at 390 px
- **THEN** the top Players sit under the season table and the page does not scroll sideways

### Requirement: 2.12.7.5.1 Season table columns kept in view
While the season table's week columns scroll inside its box, its Manager column and its Record and Points columns SHALL stay in view.

**Rationale:** With the top Players beside it, the table no longer fits 1280 px; the totals must not scroll away (owner 2026-12-12, the Season page's version).
**Traces to:** 2.12.7.5
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_season_table`

#### Scenario: Scrolled to week 14
- **WHEN** a visitor at 1280 px scrolls the week 3 table to its last column
- **THEN** the Manager names on its left and the Record and Points on its right are still in view
