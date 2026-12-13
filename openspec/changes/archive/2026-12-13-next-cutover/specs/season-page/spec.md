## MODIFIED Requirements

### Requirement: 1.6 Season page
The Season tab at `/season.html` SHALL show one season of the shown league: its standings, Preseason to now, Strength of Schedule, where each Manager finishes, week by week, and the Draft and Preseason cards.

**Rationale:** Season answers "how is this season going, and how will it end" (six-tab decision, round 4; board R5-Season).
**Traces to:** 1; 9.9.6
**Verified by:** Test: `tests/layout/test_next_season.py::test_season_page`

#### Scenario: Dynasty after week 11
- **WHEN** a visitor opens `/season.html?league=dynasty` after week 11 of 2026
- **THEN** the page shows "2026 Season", "After week 11 of 14. Six make the playoffs, weeks 15 to 17.", and the sections Standings, Preseason to Now, Strength of Schedule, Where Each Manager Finishes, Week by Week, and the 2026 Draft and 2026 Preseason Grades cards


### Requirement: 1.6.4.1 Strength of Schedule page
The page `/schedule.html` SHALL show the shown league's strength of schedule for one season in a Weekly Ranks view and a Schedule Swap view, switched by a two-button control.

**Rationale:** Board R18-ScheduleStrength (owner 2026-12-12); it replaces the classic League tab before the cutover.
**Traces to:** 1.6.4; 4.10
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_page_and_views`

#### Scenario: Switch to Schedule Swap
- **WHEN** a visitor opens `schedule.html?league=dynasty&season=2026` and presses Schedule Swap
- **THEN** the Schedule Swap table replaces the Weekly Ranks table and the Schedule Swap button is marked pressed


### Requirement: 1.6.4.1.7 Pinned Manager column below 700 px
Below 700 px each Strength of Schedule table SHALL scroll sideways inside its box, with the Manager column pinned at its left edge and each name on one line.

**Traces to:** 1.6.4.1
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_manager_column_pinned_on_phones`

#### Scenario: 390 px
- **WHEN** a visitor scrolls the Weekly Ranks table sideways at 390 px
- **THEN** the Manager names stay in view, "CheefWiggum" on one line, and the page itself does not scroll sideways


### Requirement: 1.6.7.1 Preseason Grades page
The page `/preseason.html` SHALL show one season's preseason Forecast for the shown league as a table with one row per team.

**Rationale:** Board R17-PreseasonGrades (owner 2026-12-12); it replaces the classic League tab before the cutover.
**Traces to:** 1.6.7; 1.5
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_page_shows_a_season`

#### Scenario: Dynasty 2025
- **WHEN** a visitor opens `preseason.html?league=dynasty&season=2025`
- **THEN** the heading reads "2025 Preseason Grades" over a table of 12 teams


### Requirement: 1.6.7.1.6 Preseason list below 700 px
Below 700 px the page SHALL show each team as a list row with its grade, Manager and finish, then its title and playoffs shares, Forecast record and points a week, ordered by a Sort control.

**Traces to:** 1.6.7.1; 1.6.7.1.3
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_phone_list`

#### Scenario: 390 px
- **WHEN** the 2025 page shows at 390 px
- **THEN** 12 list rows show, Sean's first with A+, 3rd, Title 35% and Playoffs 96%, and the Sort control is at least 48 px tall
