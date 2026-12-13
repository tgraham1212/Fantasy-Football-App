# league-leaders Specification

## Purpose

Lists each league's top-scoring Players by position for every week of the season and for the season so far, across every NFL Player, so the site can show who led the league and where each leader was. It serves need 3, Player Value, and feeds the leaders strip and the recap's top Players.

## Requirements

### Requirement: 6.4.3.1 Leaders file
The export SHALL write, for each league, a leaders file holding for each played week of the current season and for the season so far the 5 Players with the most points at each position of 6.4.3.1.1, scored by 6.4.3, highest first.

**Rationale:** Owner 2026-12-12: five a position is plenty for the strip; the recap takes the first three.
**Traces to:** 6.4.3; 3
**Verified by:** Test: `tests/test_leaders.py::test_leaders_file`

#### Scenario: Week 13
- **WHEN** the export runs with the 2026 week 13 stats stored
- **THEN** the dynasty leaders file lists, for week 13 and for the season, 5 Players at each of QB, RB, WR, TE and DEF, each list in falling order of that league's points

### Requirement: 6.4.3.1.1 Startable positions
The leaders lists of a league SHALL cover each position that league's starting slots can hold, FLEX counting as RB, WR and TE.

**Rationale:** Owner 2026-12-12: all startable positions in the league; dynasty starts no kicker, redraft does.
**Traces to:** 6.4.3.1
**Verified by:** Test: `tests/test_leaders.py::test_startable_positions`

#### Scenario: The two leagues
- **WHEN** the export writes both leagues' leaders files
- **THEN** dynasty has QB, RB, WR, TE and DEF lists and redraft has QB, RB, WR, TE, K and DEF lists

### Requirement: 6.4.3.1.2 Every NFL Player counted
The leaders lists SHALL count every Player with a stored stat line that week, rostered or not.

**Rationale:** Owner 2026-12-12: all Players, free agents tagged as such.
**Traces to:** 6.4.3.1; 6.4.3
**Verified by:** Test: `tests/test_leaders.py::test_free_agents_count`

#### Scenario: A free agent's big week
- **WHEN** a quarterback on no roster scores the most dynasty points of week 13
- **THEN** he is first in the week 13 QB list

### Requirement: 6.4.3.1.3 Where a leader was
Each Player in a week's list SHALL carry where he was that week (started by a Manager, on a Manager's roster but not started, or on no roster), and each Player in the season list where he is in the latest week.

**Rationale:** The strip and the recap tag a leader with his Manager, Bench or Free agent (owner 2026-12-12).
**Traces to:** 6.4.3.1
**Verified by:** Test: `tests/test_leaders.py::test_where_a_leader_was`

#### Scenario: Three leaders
- **WHEN** the week 13 RB list holds a starter of Willy's, a Player on Sean's bench and a free agent
- **THEN** they carry Willy's ID as started, Sean's ID as bench, and free agent

### Requirement: 6.4.3.1.4 Ties in a leaders list
Players with equal points (to 0.01) SHALL be listed by name, with each list holding the 5 highest whatever the ties below them.

**Rationale:** The same stats give the same lists on every rebuild.
**Traces to:** 6.4.3.1
**Verified by:** Test: `tests/test_leaders.py::test_ties_by_name`

#### Scenario: Equal points
- **WHEN** two defences both score 12.0 points for 4th place
- **THEN** the one whose name comes first alphabetically is 4th and the other 5th
