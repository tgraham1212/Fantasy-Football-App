## ADDED Requirements

### Requirement: 4.5.16 Players who scored most against a Manager
For each Manager, the Manager file SHALL list the ten Players with the most points in starts against that Manager in Meaningful Games, each with his starts, points to 0.1, mean difference from his usual game to 0.1, the Manager's record in those games and his highest game.

**Rationale:** Board R16-ManagerTabs, section 4.
**Traces to:** 4.5; 3.9.11.10
**Verified by:** Test: `tests/test_managers.py::test_scored_most_against`

#### Scenario: Eight starts
- **WHEN** a Player started 8 Meaningful Games against a Manager for 128.7 points, and the Manager won 3 of them
- **THEN** his row reads 8 starts, 128.7 points and a record of 3-5 for the Manager

#### Scenario: Agreement with the Player file
- **WHEN** a Player is on a Manager's list
- **THEN** his starts, points and mean difference equal the row for that Manager in his own file

#### Scenario: Fewer than ten
- **WHEN** only six Players have started against a Manager
- **THEN** the list holds six rows

### Requirement: 4.5.16.1 Order of the list
The list SHALL be ordered by points, highest first, then by fewer starts, then by Player name.

**Rationale:** A fixed order keeps the tenth place the same from one build to the next when two Players are level.
**Traces to:** 4.5.16
**Verified by:** Test: `tests/test_managers.py::test_scored_most_against_order`

#### Scenario: Level on points
- **WHEN** two Players have 96.1 points against a Manager, one in 5 starts and one in 6
- **THEN** the Player with 5 starts is listed first
