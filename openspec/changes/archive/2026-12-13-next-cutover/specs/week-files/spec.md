## ADDED Requirements

### Requirement: 2.2 Games data exported
Each league's site data SHALL include, for every week of the current season, each game's data: teams, Managers, mean points, win probabilities, histograms, lineups, key players, not-playing lists and the Forecast's run time, plus the record, actual scores and winner for finished weeks.

**Traces to:** 2
**Verified by:** Test: `tests/test_games_export.py::test_export_writes_games_index_and_weeks`; Test: `tests/test_games_export.py::test_export_lineup_views`

#### Scenario: Week files written
- **WHEN** the export runs in a week of the season
- **THEN** the league's site data holds a games index and one file for every week of the current season


### Requirement: 2.2.1 One week at a time
The Week page SHALL load only the week file it shows.

**Rationale:** Moved from games-page by next-cutover: the classic page it belonged to is retired, and the data it covers still feeds the site.
**Traces to:** 2.2; 9
**Verified by:** Inspection: the browser's network log on the live site, one week file per week shown on the Week page

#### Scenario: Another week opened
- **WHEN** a visitor steps to another week
- **THEN** the page fetches that week's file and no other week file


### Requirement: 2.2.2 Export without games
The export SHALL succeed without game data, leaving the Week page to say that games are not yet available.

**Rationale:** Moved from games-page by next-cutover: the classic page it belonged to is retired, and the data it covers still feeds the site.
**Traces to:** 2.2
**Verified by:** Test: `tests/test_games_export.py::test_export_without_game_files_has_no_games_entry`

#### Scenario: No game files
- **WHEN** a league has no game files
- **THEN** the export succeeds and the league index has no games entry


### Requirement: 2.2.3 Kickoff ranges in the live week file
Each game of the live week's file SHALL carry its kickoff score ranges from the pre-kickoff baseline, in the order of the game's teams.

**Rationale:** Moved from games-page by next-cutover: the classic page it belonged to is retired, and the data it covers still feeds the site.
**Traces to:** 2.2; 2.9.5.2
**Verified by:** Test: `tests/test_games_export.py::test_live_week_carries_the_kickoff_ranges`

#### Scenario: Live week exported
- **WHEN** the live week's file is written
- **THEN** each game carries both teams' kickoff ranges in the game's team order


## MODIFIED Requirements

### Requirement: 2.11.1 Points by week state
Each bench row SHALL carry Sleeper's points for a finished week, points so far and game status for the live week, and the Projection and kickoff time for a later week.

**Traces to:** 2.11
**Verified by:** Test: `tests/test_games_export.py::test_bench_rows_follow_the_week_state`

#### Scenario: Live week
- **WHEN** a bench receiver has 6.3 points with his game in the third quarter
- **THEN** his row shows 6.3 points and the in-progress status

#### Scenario: Later week
- **WHEN** week 14 has not started
- **THEN** each bench row shows the Player's week-14 Projection and his kickoff time, and no points
