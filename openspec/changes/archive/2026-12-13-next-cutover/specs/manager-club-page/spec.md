## MODIFIED Requirements

### Requirement: 4.16 Managers page
The page `/managers.html` SHALL show the wall of Manager cards of the shown league and, when the address names a Manager with `manager=`, that Manager's club page.

**Rationale:** Owner decisions 2026-11-28 (six tabs) and 2026-12-08 (a wall, then a club page each).
**Traces to:** 4; 9.9.6
**Verified by:** Test: `tests/layout/test_next_managers.py::test_managers_page`

#### Scenario: The tab
- **WHEN** a visitor opens the Managers tab of the dynasty league
- **THEN** the wall is shown with 12 current Managers and 4 former Managers, and no placeholder text

#### Scenario: A club page
- **WHEN** a visitor picks a Manager's card
- **THEN** that Manager's club page opens on the Overview tab and the address holds `manager=` with the Manager's Sleeper user id


### Requirement: 4.16.4.5.2 Keeper eligible badge
On a redraft Manager's Roster card, each keeper-eligible Player SHALL carry a gold badge reading "KE" after his name at 700 px and wider, and the words "Keeper eligible" in the line under his name below 700 px.

**Rationale:** Owner review 2026-12-08: the redraft roster needs the keeper badge, as on the current site (4.4.6.5).
**Traces to:** 4.16.4.5
**Verified by:** Test: `tests/layout/test_next_managers.py::test_keeper_eligible_badge`

#### Scenario: Redraft
- **WHEN** a redraft Manager with three keeper-eligible Players is shown at 1280 px
- **THEN** those three rows, and no others, have the badge

#### Scenario: Dynasty
- **WHEN** a dynasty Manager's roster is shown
- **THEN** no row has the badge


### Requirement: 4.16.8.3.3 Grid scrolling box
At 700 px and wider, the grid SHALL sit in a box 12 rows high, plus or minus 1 row, that scrolls on its own, with the heading row fixed at its top, reachable and scrollable by keyboard.

**Rationale:** Owner decision 2026-12-08: scrollable, showing a decent number at once.
**Traces to:** 4.16.8.3
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_grid_scrolls_in_its_box`

#### Scenario: 98 Players at 1280 px
- **WHEN** the grid holds 98 rows
- **THEN** 11 to 13 rows are visible, the heading row stays in view while the rows scroll, and the page itself is no longer than with 12 rows


### Requirement: 4.16.11.4.2 Picks scrolling box
At 700 px and wider, Every Pick SHALL sit in a box 12 rows high, plus or minus 1 row, that scrolls on its own, with the heading row fixed at its top, reachable and scrollable by keyboard.

**Rationale:** Board R16-ManagerTabs, section 3; the same box as the roster WAR grid (4.16.8.3.3).
**Traces to:** 4.16.11.4
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_picks_scroll_in_their_box`

#### Scenario: Eighty-four picks at 1280 px
- **WHEN** the Season picker is set to all drafts for a Manager with 84 picks
- **THEN** 11 to 13 rows are visible and the heading row stays in view while the rows scroll
