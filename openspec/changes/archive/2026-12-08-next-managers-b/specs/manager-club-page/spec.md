# Spec Delta

## MODIFIED Requirements

### Requirement: 4.16.1 Club page state in the address
The Manager and the open tab SHALL be kept in the address as `manager=` and `tab=` (`overview`, `h2h`, `players` or `records`).

**Rationale:** A link or a reload returns to the same place, as on the Player profile (3.9.1).
**Traces to:** 4.16
**Verified by:** Test: `tests/layout/test_next_managers.py::test_club_page_address`

#### Scenario: Head to Head, reloaded
- **WHEN** a visitor opens a club page's Head to Head tab and reloads
- **THEN** the address holds `tab=h2h` and the same tab of the same Manager is shown

#### Scenario: Records, reloaded
- **WHEN** a visitor opens a club page's Records tab and reloads
- **THEN** the address holds `tab=records` and the same tab of the same Manager is shown

### Requirement: 4.16.3.2 Tabs to come
The tab row SHALL show Trades and Drafts after Overview, Head to Head, Players and Records as greyed-out tabs that open nothing and are announced as unavailable.

**Rationale:** Owner decision 2026-12-08: greyed out until next-managers-c builds them.
**Traces to:** 4.16.3
**Verified by:** Test: `tests/layout/test_next_managers.py::test_tabs_to_come`

#### Scenario: Six tabs
- **WHEN** a club page is shown
- **THEN** the tab row reads Overview, Head to Head, Players, Records, Trades and Drafts, the first four are links and the last two are not

### Requirement: 4.16.6 Club page on a phone
Below 700 px, the club page SHALL be one column: on Overview in the order This Season, Roster, Every Season, Club Legends; on Head to Head the cards first, then rows that open on a tap; on Players and Records each card under the last, in the order of the wider page.

**Rationale:** Board R14-Managers, section 4: what is happening now leads on a phone.
**Traces to:** 4.16; 9.2
**Verified by:** Test: `tests/layout/test_next_managers.py::test_club_page_on_a_phone`

#### Scenario: 390 px
- **WHEN** a club page is shown at 390 px
- **THEN** This Season is the first card, every row and control is 48 px high or more, and the page does not scroll sideways

#### Scenario: Records at 390 px
- **WHEN** a club page's Records tab is shown at 390 px
- **THEN** the nine report card cards are one column and the page does not scroll sideways

## ADDED Requirements

### Requirement: 4.16.8 Players tab
For a current Manager, the Players tab SHALL show three cards: Best Lineup on Paper, WAR by Position and WAR Earned on This Roster.

**Rationale:** Board "Manager: Players tab" (canvas page Final), as reworked in Round 7.
**Traces to:** 4.16
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_players_tab`

#### Scenario: A current Manager
- **WHEN** a current Manager's Players tab is opened
- **THEN** the three cards are drawn and the address holds `tab=players`

### Requirement: 4.16.8.1 Best Lineup on Paper card
The Best Lineup on Paper card SHALL show, for each position of the lineup comparison (4.5.14), the Players chosen, the Manager's points per game above replacement, the league average and the rank among the current Managers, beside a radar with one spoke a position.

**Rationale:** Board "Manager: Players tab"; owner, Round 7: a small radar beside a table, not a large chart.
**Traces to:** 4.16.8; 4.5.14
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_best_lineup_card`

#### Scenario: Six positions
- **WHEN** a dynasty Manager's Players tab is shown
- **THEN** the table has the rows QB, RB, WR, TE, FLEX and DEF, each value, average and rank equal the Manager file, and the radar has six spokes

### Requirement: 4.16.8.2 WAR by Position card
The WAR by Position card SHALL show the Manager's all-time roster WAR at each position (3.3.9.3) on a bar from the centre, right in the better colour for a positive value and left in the worse colour for a negative one, with the value to 1 decimal place.

**Rationale:** Board "Manager: Players tab": where the roster has been strong and weak.
**Traces to:** 4.16.8; 3.3.9.3; 9.9.4
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_war_by_position_card`

#### Scenario: A weak position
- **WHEN** a Manager's all-time wide receiver WAR is below zero
- **THEN** the WR bar runs left in the worse colour and its value carries a minus sign

### Requirement: 4.16.8.3 Roster WAR grid
The WAR Earned on This Roster card SHALL list every Player the roster WAR file holds for the Manager, each with position, name, club tier, the WAR of each season on a blue-to-red cell, a line of the running total, weeks on the roster and total WAR.

**Rationale:** Owner decision 2026-12-08: every Player who has been on the roster, defences and kickers included.
**Traces to:** 4.16.8; 3.3.9; 3.3.9.6.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_roster_war_grid`

#### Scenario: Every Player
- **WHEN** the roster WAR file holds 98 Players for a Manager
- **THEN** the grid has 98 rows and each row's season cells, weeks and total equal the file

#### Scenario: A season off the roster
- **WHEN** a Player was on the roster in 2023 and 2025 only
- **THEN** his 2022, 2024 and 2026 cells are empty

### Requirement: 4.16.8.3.1 Grid order
The grid SHALL open ordered by weeks on the roster, most first, ties by total WAR, and reorder on a press of the Player, Weeks, Total or a season heading, a second press reversing the order.

**Rationale:** Owner decision 2026-12-08: default order by total time on the roster; sortable as the Player standings are (3.8.5.2).
**Traces to:** 4.16.8.3; 3.8.5.2
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_grid_order`

#### Scenario: Default
- **WHEN** the grid is first shown
- **THEN** the first row is the Player with the most weeks on the roster and the Weeks heading is marked as the sort

#### Scenario: By a season
- **WHEN** a visitor presses the 2025 heading
- **THEN** the rows are ordered by 2025 WAR, highest first, with Players off the roster that season last

### Requirement: 4.16.8.3.2 Grid filters
The grid SHALL carry a position picker and a name search that together limit its rows, with a count of the rows shown.

**Rationale:** Owner decision 2026-12-08: a Manager has had 57 to 190 Players; the controls are the Player standings' (3.8.5.1).
**Traces to:** 4.16.8.3; 3.8.5.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_grid_filters`

#### Scenario: Running backs named Taylor
- **WHEN** a visitor picks RB and types "taylor"
- **THEN** only running backs whose name holds "taylor", in any letter case, are listed and the count equals the rows

#### Scenario: Nothing matches
- **WHEN** no Player matches
- **THEN** one line says so in place of the rows

### Requirement: 4.16.8.3.3 Grid scrolling box
At 700 px and wider, the grid SHALL sit in a box 12 rows high, plus or minus 1 row, that scrolls on its own, with the heading row fixed at its top, reachable and scrollable by keyboard.

**Rationale:** Owner decision 2026-12-08: scrollable, showing a decent number at once.
**Traces to:** 4.16.8.3; 9.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_grid_scrolls_in_its_box`

#### Scenario: 98 Players at 1280 px
- **WHEN** the grid holds 98 rows
- **THEN** 11 to 13 rows are visible, the heading row stays in view while the rows scroll, and the page itself is no longer than with 12 rows

### Requirement: 4.16.8.3.4 Grid on a phone
Below 700 px, the grid SHALL be a list of rows at least 48 px high showing Player, tier, weeks and total, the first 15 with a "Show all" button, each row opening on a tap to its seasons, with no box that scrolls on its own.

**Rationale:** Owner decision 2026-12-08 (answer 2).
**Traces to:** 4.16.8.3; 4.16.6; 9.2
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_grid_on_a_phone`

#### Scenario: 390 px
- **WHEN** the grid holds 98 Players at 390 px
- **THEN** 15 rows and a "Show all" button are shown, a tap on a row shows that Player's seasons, and "Show all" lists all 98

### Requirement: 4.16.8.4 Former Manager Players tab
For a former Manager, the Players tab SHALL show WAR by Position and WAR Earned on This Roster, without Best Lineup on Paper.

**Rationale:** Owner decision 2026-12-08: a former Manager has no roster to start.
**Traces to:** 4.16.8; 4.5.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_former_manager_tabs`

#### Scenario: A former Manager
- **WHEN** a former Manager's Players tab is shown
- **THEN** two cards are drawn and neither is Best Lineup on Paper

### Requirement: 4.16.9 Records tab
For a current Manager, the Records tab SHALL show Best At and Weakest At, the report card under the heading Against the League, Personal Records and Luck, in that order.

**Rationale:** Board "Manager: Records tab (with the report card)"; owner, Round 7: the report card merged into Records.
**Traces to:** 4.16
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_records_tab`

#### Scenario: A current Manager
- **WHEN** a current Manager's Records tab is opened
- **THEN** the four parts are drawn in that order and the address holds `tab=records`

### Requirement: 4.16.9.1 Report card
The report card SHALL show one card for each measure of 4.5.15, with its name, the Manager's value, the rank among the current Managers on a chip from blue (best) to red (worst), and a strip with one dot a Manager, the worst at the left and this Manager's dot larger and in their colour.

**Rationale:** Board "Manager: Records tab"; owner, Round 6: the dot strips.
**Traces to:** 4.16.9; 4.5.15; 9.9.4
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_report_card`

#### Scenario: Third of twelve
- **WHEN** a Manager's all-time win rate is the third highest of 12
- **THEN** the card reads "3rd of 12" on a blue chip and the Manager's dot is the third from the right

#### Scenario: A tie
- **WHEN** two Managers share the third highest value
- **THEN** each card reads "Tied 3rd"

#### Scenario: Whose dot
- **WHEN** a visitor points at or taps a dot on a strip
- **THEN** that Manager's name shows under the strip, between "Worst" and "Best"

### Requirement: 4.16.9.1.1 Measure without a value
For a measure the Manager file gives no value (4.5.15.2), the card SHALL show the measure's name and words saying why, with no rank and no dot for that Manager, the other Managers' dots staying.

**Rationale:** Owner decision 2026-12-08 (answer 3): the "No trades" card, with all nine cards in both leagues.
**Traces to:** 4.16.9.1; 4.5.15.2
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_report_card_without_a_value`

#### Scenario: No trades
- **WHEN** a redraft Manager has made no trade
- **THEN** the Trade Net card reads "No trades", shows no rank, and its strip has 9 dots, none larger

### Requirement: 4.16.9.2 Best At and Weakest At
The Records tab SHALL name, under Best At, up to three measures where the Manager ranks highest in the upper half of the Managers ranked and, under Weakest At, up to three where the Manager ranks lowest in the lower half, with every measure tied on the third.

**Rationale:** Owner, 2026-12-08: three each, ties named; a Manager ranked 2nd is not "weakest" at it.
**Traces to:** 4.16.9; 4.5.15.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_best_and_weakest`

#### Scenario: Ranks 1, 2, 4, 4
- **WHEN** a Manager's best ranks are 1st, 2nd and two measures at 4th
- **THEN** Best At names four measures

#### Scenario: One weak measure
- **WHEN** a Manager ranks 10th of 12 on one measure and 3rd or better on the other eight
- **THEN** Weakest At names that one measure

#### Scenario: Nothing in the lower half
- **WHEN** a Manager ranks in the upper half on every measure
- **THEN** Weakest At reads that nothing is in the lower half of the league

### Requirement: 4.16.9.3 Personal Records
The Records tab SHALL show the Manager's eight records of 4.5.5, each with its value, the week or season and opponent, and its rank in league history (4.5.5.1).

**Rationale:** Board "Manager: Records tab"; owner, Round 6: the high score moves to Records.
**Traces to:** 4.16.9; 4.5.5; 4.5.5.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_personal_records`

#### Scenario: High score
- **WHEN** a Manager's high score is 170.64 in Week 8 of 2025 and ranks 4th
- **THEN** the card reads 170.6, "Week 8, 2025" with the opponent's name, and "4th in league history"

### Requirement: 4.16.9.3.1 League records held
Under Personal Records, the Records tab SHALL list every Record Book list of 4.8.9 on which the Manager holds first place, with its value and season, or one line saying the Manager holds none.

**Rationale:** The former Manager card on History held this list until 2026-12-08; owner, 2026-12-08: under Personal Records.
**Traces to:** 4.16.9.3; 4.8.9
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_league_records_held`

#### Scenario: Two records
- **WHEN** a Manager is first on the highest score and the largest win lists
- **THEN** both are listed with their values and seasons

#### Scenario: None
- **WHEN** a Manager is first on no list
- **THEN** one line says so

### Requirement: 4.16.9.4 Luck
The Records tab SHALL show the Manager's luck figures of 4.5.6 and 4.5.6.1: the all-play record and, each to 1 decimal place, wins above pace, opponents' points per game against the league average and bench points, with one help tip on the heading explaining all four.

**Rationale:** Board "Manager: Records tab"; owner, 2026-12-08: explanations in the help tip.
**Traces to:** 4.16.9; 4.5.6; 4.5.6.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_luck_card`

#### Scenario: Unlucky
- **WHEN** a Manager's wins above pace is −1.91
- **THEN** the figure reads −1.9 in the worse colour

### Requirement: 4.16.9.5 Former Manager Records tab
For a former Manager, the Records tab SHALL show Personal Records, the league records held and Luck, without Best At, Weakest At and the report card.

**Rationale:** Owner decision 2026-12-08 (answer 4): the report card ranks the current Managers.
**Traces to:** 4.16.9; 4.5.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_former_manager_tabs`

#### Scenario: A former Manager
- **WHEN** a former Manager's Records tab is shown
- **THEN** Personal Records, the league records held and Luck are drawn and no report card is
