# Spec Delta

## MODIFIED Requirements

### Requirement: 1.6.4 Strength of Schedule
Season SHALL show, for each Manager, bars for the average weekly rank of the opponents already played and of those still to play, and the season figure, ordered toughest first, with a link to the shown season's Strength of Schedule page (1.6.4.1).

**Rationale:** Board R5-Season; the full tab moves from the classic site to its own `/next/` page before the cutover (owner 2026-12-12).
**Traces to:** 1.6; 4.10.2.1
**Verified by:** Test: `tests/layout/test_next_season.py::test_strength_of_schedule`

#### Scenario: CheefWiggum
- **WHEN** CheefWiggum's opponents averaged weekly rank 4.91 so far, 4.67 still to play and 4.86 for the season, the lowest season figure
- **THEN** CheefWiggum is first, with bars marked 4.9 and 4.7, the season figure 4.9, and the link opens `schedule.html?league=dynasty&season=2026`

### Requirement: 1.6.7 Draft and Preseason cards
Season SHALL end with a card for the shown season's draft, opening that draft on History's Drafts tab, and a card for its preseason grades, opening that season on the Preseason Grades page (1.6.7.1).

**Rationale:** Every draft has its `/next/` home on History (owner 2026-11-30); the preseason grades get theirs before the cutover (owner 2026-12-12).
**Traces to:** 1.6; 4.11; 1.5
**Verified by:** Test: `tests/layout/test_next_season.py::test_detail_cards`

#### Scenario: 2026
- **WHEN** the dynasty Season page shows 2026
- **THEN** "2026 Draft" opens `history.html?league=dynasty&tab=drafts&draft=2026` and "2026 Preseason Grades" opens `preseason.html?league=dynasty&season=2026`

## ADDED Requirements

### Requirement: 1.6.4.1 Strength of Schedule page
The page `/next/schedule.html` SHALL show the shown league's strength of schedule for one season in a Weekly Ranks view and a Schedule Swap view, switched by a two-button control.

**Rationale:** Board R18-ScheduleStrength (owner 2026-12-12); it replaces the classic League tab before the cutover.
**Traces to:** 1.6.4; 4.10
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_page_and_views`

#### Scenario: Switch to Schedule Swap
- **WHEN** a visitor opens `schedule.html?league=dynasty&season=2026` and presses Schedule Swap
- **THEN** the Schedule Swap table replaces the Weekly Ranks table and the Schedule Swap button is marked pressed

### Requirement: 1.6.4.1.1 Schedule seasons
The Strength of Schedule page SHALL offer every stored season of the league as a link, the current season shown on opening.

**Traces to:** 1.6.4.1
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_season_links`

#### Scenario: Dynasty
- **WHEN** a visitor opens the dynasty Strength of Schedule page with no season named
- **THEN** links for 2022 to 2026 show, with 2026 marked as the shown season

### Requirement: 1.6.4.1.2 Schedule season and view in the address
The Strength of Schedule page address SHALL name the shown season and view, so that opening the address shows them.

**Traces to:** 1.6.4.1
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_address_names_season_and_view`

#### Scenario: A shared link
- **WHEN** a visitor opens `schedule.html?league=dynasty&season=2024&view=swap`
- **THEN** the 2024 Schedule Swap table shows

### Requirement: 1.6.4.1.3 Weekly Ranks table
The Weekly Ranks table SHALL have one row per Manager in Weekly Ranks order, giving the Manager's record, their rank as "1st Hardest" and the like, their Season and Played mean opponent ranks, and one cell per regular-season week.

**Traces to:** 1.6.4.1; 4.10.2.1; 4.10.2.2
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_weekly_ranks_table`

#### Scenario: 2026 through week 13
- **WHEN** the dynasty 2026 Weekly Ranks table shows with 13 weeks played
- **THEN** CheefWiggum's row is first, reads "1st Hardest", 1–12, Season 5.07 and Played 4.92, and has 14 week cells

### Requirement: 1.6.4.1.3.1 Week cell
Each week cell SHALL show the opponent's rank by points that week, with the opponent's name and points on hover and keyboard focus.

**Rationale:** Owner 2026-12-12: points, rank and the opponent's dot in one cell were too busy.
**Traces to:** 1.6.4.1.3
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_week_cell`

#### Scenario: CheefWiggum, week 1
- **WHEN** a visitor points at CheefWiggum's week 1 cell
- **THEN** the cell reads 2 and its tip names Tim and 140.0 points

### Requirement: 1.6.4.1.3.2 Week cell colours
Each played week's cell SHALL be filled by the opponent's weekly rank in four equal groups of the league's teams, from the Season page week table's deepest blue for the top scorers to its deepest red for the lowest.

**Rationale:** Owner 2026-12-12: match the Season table, where blue means the most points.
**Traces to:** 1.6.4.1.3; 9.9
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_week_cell_colours`

#### Scenario: A rank-2 opponent
- **WHEN** a dynasty week cell holds rank 2 of 12
- **THEN** it has the deepest blue fill, and a rank-11 cell has the deepest red

### Requirement: 1.6.4.1.3.3 Forecast weeks on Weekly Ranks
Each upcoming week's cell SHALL have no fill and a dashed edge, under a week heading marked "Forecast".

**Traces to:** 1.6.4.1.3; 4.10.3
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_forecast_weeks`

#### Scenario: Week 14
- **WHEN** the 2026 table shows before week 14 is played
- **THEN** every week 14 cell is unfilled with a dashed edge, and its heading reads 14 over "Forecast"

### Requirement: 1.6.4.1.4 Schedule Swap table
The Schedule Swap table SHALL have one row and one schedule column per Manager, both in Schedule Swap order, giving each row's rank as "1st Hardest" and the like, wins under each schedule to one decimal with the row's own schedule ringed in gold, and Own, Average and Index columns.

**Rationale:** Owner 2026-12-12: no Range column.
**Traces to:** 1.6.4.1; 4.10.4.3; 4.10.4.4
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_schedule_swap_table`

#### Scenario: CheefWiggum in 2026
- **WHEN** the 2026 Schedule Swap table shows
- **THEN** CheefWiggum's row is first, its own-schedule cell reads 1.4 in a gold ring, and its Own, Average and Index read 1.4, 3.8 and +2.4

### Requirement: 1.6.4.1.4.1 Schedule Swap colours
Each swap cell other than the row's own SHALL be filled blue when its wins exceed the row's own-schedule wins by more than 0.25 and red when they fall short by more than 0.25, deeper at 1 and at 2 wins apart, and left unfilled otherwise.

**Traces to:** 1.6.4.1.4
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_schedule_swap_colours`

#### Scenario: Two cells of one row
- **WHEN** a row's own-schedule wins are 6.6 and two of its cells read 9.4 and 6.7
- **THEN** the 9.4 cell has the deepest blue and the 6.7 cell is unfilled

### Requirement: 1.6.4.1.5 Sortable schedule columns
The Rank, Season and Played headers of Weekly Ranks and the Rank, Own, Average and Index headers of Schedule Swap SHALL sort their table when pressed.

**Traces to:** 1.6.4.1; 1.6.4.1.3; 1.6.4.1.4
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_sortable_columns`

#### Scenario: Sort by Played
- **WHEN** a visitor presses Played on the 2026 Weekly Ranks table
- **THEN** the rows order by Played mean, lowest first, and the header shows the sort direction

### Requirement: 1.6.4.1.6 Schedule measures explained
Each view SHALL say above its table what its cells hold and which end is the hardest schedule.

**Traces to:** 1.6.4.1; 8
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_measures_explained`

#### Scenario: Schedule Swap
- **WHEN** the Schedule Swap view shows
- **THEN** the text above the table says each row is that Manager's weekly scores against every schedule and that the highest Index is the hardest schedule

### Requirement: 1.6.4.1.7 Pinned Manager column below 700 px
Below 700 px each Strength of Schedule table SHALL scroll sideways inside its box, with the Manager column pinned at its left edge and each name on one line.

**Traces to:** 1.6.4.1; 9.2.1
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_manager_column_pinned_on_phones`

#### Scenario: 390 px
- **WHEN** a visitor scrolls the Weekly Ranks table sideways at 390 px
- **THEN** the Manager names stay in view, "CheefWiggum" on one line, and the page itself does not scroll sideways

### Requirement: 1.6.4.1.7.1 Summary columns first below 700 px
Below 700 px the only columns between the Manager column and the cells SHALL be the rank and the Season mean (Weekly Ranks) or the rank and Index (Schedule Swap).

**Rationale:** The ranking then reads without scrolling.
**Traces to:** 1.6.4.1.7
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_summary_columns_first_on_phones`

#### Scenario: Schedule Swap at 390 px
- **WHEN** the Schedule Swap table shows at 390 px
- **THEN** its columns read Manager, Rank, Index, then the schedule columns

### Requirement: 1.6.4.1.8 Manager names on the schedule page
Each Manager name on the Strength of Schedule page SHALL be written in that Manager's text tone (9.9.5.3), with no colour dot.

**Rationale:** Owner 2026-12-12: write the names in their colours instead of adding dots.
**Traces to:** 1.6.4.1; 9.9.5.3
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_names_in_manager_colours`

#### Scenario: Schedule Swap headers
- **WHEN** the Schedule Swap table shows
- **THEN** each row's Manager name and each schedule column's name is in that Manager's text tone, and the table holds no colour dots

### Requirement: 1.6.7.1 Preseason Grades page
The page `/next/preseason.html` SHALL show one season's preseason Forecast for the shown league as a table with one row per team.

**Rationale:** Board R17-PreseasonGrades (owner 2026-12-12); it replaces the classic League tab before the cutover.
**Traces to:** 1.6.7; 1.5
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_page_shows_a_season`

#### Scenario: Dynasty 2025
- **WHEN** a visitor opens `preseason.html?league=dynasty&season=2025`
- **THEN** the heading reads "2025 Preseason Grades" over a table of 12 teams

### Requirement: 1.6.7.1.1 Preseason seasons
The Preseason Grades page SHALL offer every season with a preseason Forecast as a link, the latest shown on opening.

**Traces to:** 1.6.7.1
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_season_links`

#### Scenario: Dynasty
- **WHEN** a visitor opens the dynasty Preseason Grades page with no season named
- **THEN** links for 2022 to 2026 show, with 2026 marked as the shown season

### Requirement: 1.6.7.1.2 Preseason season in the address
The Preseason Grades page address SHALL name the shown season, so that opening the address shows it.

**Traces to:** 1.6.7.1
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_address_names_the_season`

#### Scenario: Pick 2023
- **WHEN** a visitor picks 2023
- **THEN** the address reads `season=2023` and reopening it shows 2023

### Requirement: 1.6.7.1.3 Preseason table
The preseason table SHALL have the columns Grade, Manager, Title, Playoffs, Last Place, Forecast Record, Points a Week, Wins Saved and Finish, ordered by title share, highest first, on opening.

**Rationale:** Owner 2026-12-12: sorted by title share.
**Traces to:** 1.6.7.1; 1.5.4
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_table_columns_and_order`

#### Scenario: Dynasty 2025
- **WHEN** the 2025 table opens
- **THEN** Sean (35%) is first and Cory (25%) second

### Requirement: 1.6.7.1.3.1 Preseason share bars
Each Title, Playoffs and Last Place cell SHALL show its share as a percentage and as a bar whose length is the share of the bar's full width.

**Traces to:** 1.6.7.1.3
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_share_bars`

#### Scenario: Sean's playoffs
- **WHEN** Sean's 2025 Playoffs cell shows 96%
- **THEN** its bar fills 96% (+/-2) of its track

### Requirement: 1.6.7.1.3.2 Sortable preseason table
Each column header of the preseason table SHALL sort the table when pressed.

**Traces to:** 1.6.7.1.3
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_table_sorting`

#### Scenario: Sort by Finish
- **WHEN** a visitor presses Finish on the 2025 table
- **THEN** Cory (1st) is first and Z28kid86 (2nd) second

### Requirement: 1.6.7.1.3.3 Draft Strength column on the page
For a redraft season the preseason table SHALL add a Draft Strength column after Points a Week, giving each team's draft strength rank as an ordinal.

**Rationale:** Owner 2026-12-12: the column stays, without the classic note under the table.
**Traces to:** 1.6.7.1.3; 1.5.6.1
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_draft_strength_column`

#### Scenario: Redraft and dynasty
- **WHEN** the redraft 2025 table and the dynasty 2025 table show
- **THEN** the redraft table has a Draft Strength column of ordinals and the dynasty table has none

### Requirement: 1.6.7.1.3.4 Finish
The Finish column SHALL give each team's final place as an ordinal, marked gold, silver and bronze for 1st to 3rd, and stay blank for a season not yet finished.

**Traces to:** 1.6.7.1.3
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_finish_column`

#### Scenario: 2025 and 2026
- **WHEN** the 2025 table and the 2026 table show
- **THEN** Cory's 2025 finish reads 1st in gold and every 2026 finish is blank

### Requirement: 1.6.7.1.4 Grade explained on the grade
Each grade on the page SHALL show, on hover, keyboard focus or tap, the band its letter stands for.

**Rationale:** Owner 2026-12-12: no key under the table; a grade explains itself.
**Traces to:** 1.6.7.1; 1.5.5
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_grade_explained`

#### Scenario: Cory's A
- **WHEN** a visitor points at Cory's 2025 grade A
- **THEN** a tip reads that A is a Title Contender, a title share of 15% or more

### Requirement: 1.6.7.1.5 Season not yet finished
For a season not yet finished the page SHALL say that Finish fills in when the season ends, with a link to the Season page.

**Traces to:** 1.6.7.1; 1.6.3
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_season_in_progress`

#### Scenario: 2026
- **WHEN** the 2026 page shows during week 14
- **THEN** the text under the heading says Finish fills in when the season ends and links to the 2026 Season page

### Requirement: 1.6.7.1.6 Preseason list below 700 px
Below 700 px the page SHALL show each team as a list row with its grade, Manager and finish, then its title and playoffs shares, Forecast record and points a week, ordered by a Sort control.

**Traces to:** 1.6.7.1; 1.6.7.1.3; 9.2.1
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_phone_list`

#### Scenario: 390 px
- **WHEN** the 2025 page shows at 390 px
- **THEN** 12 list rows show, Sean's first with A+, 3rd, Title 35% and Playoffs 96%, and the Sort control is at least 48 px tall

### Requirement: 1.6.7.1.7 Manager names on the preseason page
Each Manager name on the Preseason Grades page SHALL be written in that Manager's text tone (9.9.5.3), with no colour dot.

**Rationale:** Owner 2026-12-12: write the names in their colours instead of adding dots.
**Traces to:** 1.6.7.1; 9.9.5.3
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_names_in_manager_colours`

#### Scenario: Sean
- **WHEN** the 2025 table shows
- **THEN** Sean's name is in his text tone and the table holds no colour dots
