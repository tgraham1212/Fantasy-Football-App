## MODIFIED Requirements

### Requirement: 3.8 Players page
The Players tab at `/players.html` SHALL show the shown league's Players in four views: Awards, Standings, Charts and Positions.

**Rationale:** Owner decision 2026-12-01: the Players tab is the central place for Player data (boards R11-PlayersHub and PH-Players).
**Traces to:** 3; 9.9.6
**Verified by:** Test: `tests/layout/test_next_players.py::test_players_page`

#### Scenario: Dynasty
- **WHEN** a visitor opens `/players.html?league=dynasty`
- **THEN** the page holds the award cards, the standings, the charts and, under Positions, the Positions charts


### Requirement: 3.8.10 Positions charts
The Positions sub-tab SHALL draw, for the picked season, one chart a position with a row for each Manager, each of that Manager's Players as a dot on a points-per-game axis, and the position's replacement line.

**Rationale:** Board R11-PlayersHub: the depth chart by Manager stays as on the current site (3.1.2 to 3.1.5), redrawn in the `/next/` style.
**Traces to:** 3.8; 9.9.8
**Verified by:** Test: `tests/layout/test_next_players.py::test_positions_charts`

#### Scenario: Dynasty
- **WHEN** the dynasty Positions sub-tab shows 2026
- **THEN** each position in the positions file has a chart with one row for each current Manager and a replacement line


### Requirement: 3.8.10.1 Position dot note
Each Positions dot SHALL give its Player's name, points per game and, where stored, injury status and taxi squad on hover, on tap and, from the keyboard, with the left and right arrow keys on its Manager's row.

**Rationale:** Keeps the current site's dot popup (3.1.10). Owner decision 2026-12-07: no step buttons; a row is the focus target (9.4.5).
**Traces to:** 3.8.10
**Verified by:** Test: `tests/layout/test_next_players.py::test_position_dot_note`

#### Scenario: Tap
- **WHEN** a visitor taps a dot
- **THEN** a note shows that Player's full name and points per game

#### Scenario: Keyboard
- **WHEN** a Manager's row has focus and the visitor presses the left arrow key
- **THEN** the note moves from that Manager's best Player to his next


### Requirement: 3.8.12 League without hub data
For a league with no hub file, the Players page SHALL state that Player data is not built yet.

**Rationale:** A fresh checkout or a failed build still gives a page that says what is missing.
**Traces to:** 3.8
**Verified by:** Test: `tests/layout/test_next_players.py::test_no_hub_data`

#### Scenario: No file
- **WHEN** the league's entry in `data/index.json` has no hub files
- **THEN** the page shows the message and the link, and no empty cards
