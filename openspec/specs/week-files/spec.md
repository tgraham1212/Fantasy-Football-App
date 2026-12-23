# week-files Specification

## Purpose

What each week's site data file holds for the Week page: every team's starters, bench, IR and taxi Players with that week's points, game status and win probability added.

## Requirements

### Requirement: 2.11 Bench groups in week files
Each team in a week file SHALL list every rostered Player who is not a starter that week, each with his name, position, group (bench, IR or taxi), points and game status.

**Rationale:** The Week page shows each team's bench, IR and taxi groups with that week's points, not season averages (canvas board R4-Week).
**Traces to:** 2; 2.2
**Verified by:** Test: `tests/test_games_export.py::test_week_file_lists_bench_groups`

#### Scenario: Finished week
- **WHEN** the export writes finished week 12 for a dynasty team with 8 starters, 10 bench, 2 IR and 1 taxi Player
- **THEN** that team's bench list holds 13 rows: 10 in the bench group, 2 in IR and 1 in taxi, each with his week-12 points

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

### Requirement: 2.11.2 Groups from the week's roster
The IR and taxi groups of a week SHALL come from that week's roster record, so a Player moved off IR after the week keeps his IR group for that week.

**Traces to:** 2.11; 2.6.3
**Verified by:** Test: `tests/test_games_export.py::test_groups_come_from_the_week_record`

#### Scenario: Back from IR
- **WHEN** a Player was on IR in week 11 and is activated in week 12
- **THEN** week 11's file lists him in IR and week 12's file lists him by his week-12 group

### Requirement: 2.11.2.1 Weeks without a roster record
For a week with no roster record, the bench list SHALL put every non-starter in the bench group, except the taxi Players described in 2.11.2.2, and mark the team's IR group as unknown.

**Rationale:** Git holds roster history only from 2026-11-13, so who was on IR in weeks 1 to 9 of 2026 is unknown; the page shows that instead of guessing.
**Traces to:** 2.11.2
**Verified by:** Test: `tests/test_games_export.py::test_week_without_groups_marks_ir_unknown`

#### Scenario: Week 6 of 2026
- **WHEN** the export writes week 6, which has no roster record
- **THEN** every non-starter who is not a taxi Player is in the bench group, and the team's IR group is marked unknown

### Requirement: 2.11.2.2 Taxi Players for the whole season
For a week with no roster record, each Player on a team's taxi squad now SHALL be in its taxi group for every week this season he was on that roster.

**Rationale:** League rules keep a Player on the taxi squad from the day he joins the roster.
**Traces to:** 2.11.2; 2.11.2.1
**Verified by:** Test: `tests/test_games_export.py::test_current_taxi_players_fill_earlier_weeks`

#### Scenario: Drafted rookie on the taxi squad
- **WHEN** a rookie drafted in August is on the taxi squad now, and week 6 has no roster record
- **THEN** week 6's file lists him in the taxi group

#### Scenario: Taxi Player who joined in week 8
- **WHEN** a Player on the taxi squad now was added to the roster in week 8
- **THEN** he is in the taxi group from week 8 and is not listed in weeks 1 to 7

### Requirement: 2.11.3 Groups follow the roster settings
A week file SHALL list only the groups the league's roster settings allow.

**Traces to:** 2.11
**Verified by:** Test: `tests/test_games_export.py::test_redraft_has_no_taxi_group`

#### Scenario: Redraft league
- **WHEN** the export writes a week for the redraft league, which has 1 IR slot and no taxi slots
- **THEN** no row in its week files is in the taxi group

### Requirement: 2.11.4 Out mark on rows
Each starter row and bench row of a Player whose Projection for the week is marked withdrawn SHALL carry an out mark.

**Rationale:** The pages show "Out" from the file; they do not read the Projection store.
**Traces to:** 2.11; 6.3.6
**Verified by:** Test: `tests/test_games_export.py::test_rows_carry_the_out_mark`

#### Scenario: Bench Player ruled out
- **WHEN** a bench Player's week-14 Projection is marked withdrawn
- **THEN** his bench row carries the out mark and a Projection of 0

### Requirement: 2.11.5 Game clock on bench rows
In the current week's file, each bench row of a Player whose game is in progress SHALL carry the quarter and clock of his game, as the starter rows do.

**Rationale:** The Week page shows the clock for bench and taxi Players too (2.12.2.4) and reads only the file.
**Traces to:** 2.11; 2.11.1
**Verified by:** Test: `tests/test_games_export.py::test_bench_rows_carry_the_game_clock`

#### Scenario: Bench Player in the third quarter
- **WHEN** a bench Player's game is in the third quarter with 4:12 left
- **THEN** his bench row carries "Q3 4:12", and a bench Player yet to play carries no clock

### Requirement: 2.11.6 Stat line on rows
Each starter and bench-group row of a Player whose game is in progress or over SHALL carry his stat line: every stat the league scores of which he has an amount other than 0, bonuses left out, in one fixed order.

**Rationale:** Owner 2026-12-11: scoring stats only, none at 0, no bonuses.
**Traces to:** 2.11; 6.4.3
**Verified by:** Test: `tests/test_stat_lines.py::test_line_holds_scoring_stats_only`; Test: `tests/test_games_export.py::test_rows_carry_the_stat_line`

#### Scenario: Receiver
- **WHEN** a receiver has 9 targets, 2 receptions, 14 receiving yards and 56 snaps, in a league that scores receptions and receiving yards
- **THEN** his line is 2 receptions and 14 receiving yards

#### Scenario: Bonus left out
- **WHEN** a receiver has 172 receiving yards in the league that scores a 100-yard bonus
- **THEN** his line carries 172 receiving yards and no bonus

#### Scenario: Stat scored in one league only
- **WHEN** a kicker has 112 field goal yards and 3 extra points
- **THEN** his redraft line is 112 field goal yards and 3 extra points

#### Scenario: Player yet to play
- **WHEN** a Player's game has not kicked off
- **THEN** his row carries no stat line

### Requirement: 2.11.6.1 Points allowed on a defence's line
The stat line of a defence SHALL carry the points it has allowed, 0 included, wherever the league scores points allowed.

**Rationale:** The league scores points allowed by bracket; the bracket alone ("7 to 13") reads worse than the number.
**Traces to:** 2.11.6
**Verified by:** Test: `tests/test_stat_lines.py::test_defence_line_carries_points_allowed`

#### Scenario: Seven allowed
- **WHEN** a defence has 2 sacks, 1 interception and has allowed 7 points
- **THEN** its line is 2 sacks, 1 interception and 7 points allowed

#### Scenario: Shutout so far
- **WHEN** a defence in progress has allowed 0 points and has no other scoring stat
- **THEN** its line is 0 points allowed

### Requirement: 2.11.6.2 Stat line agrees with the points
For a Player whose game is over, the points of the stats on his line plus his bonuses under the league's scoring SHALL equal the points on his row to within 0.05.

**Rationale:** Sleeper's own total is the independent check that the line is complete; the week 14 Thursday game agreed for 12 of 12 Players once final.
**Traces to:** 2.11.6; 6.4.3
**Verified by:** Test: `tests/test_stat_lines.py::test_final_lines_agree_with_the_points`

#### Scenario: Finished starter
- **WHEN** a finished starter's row shows 19.3 points
- **THEN** the stats on his line, scored by the league's settings with his bonuses added, total between 19.25 and 19.35

### Requirement: 2.11.7 Live Projection on starter rows
Each starter row of a Player in progress SHALL carry his live Projection, rounded to 0.01: his points so far plus the share of his game left times his pregame Projection, a defence's less its points-allowed credit (1.1.12.5.2).

**Rationale:** Owner 2026-12-11: a Projection that follows the game.
**Traces to:** 2.11; 1.1.12.5.1
**Verified by:** Test: `tests/test_games_export.py::test_starter_in_progress_carries_the_live_projection`

#### Scenario: Half time
- **WHEN** a starter projected at 19.4 has 14.3 points with half of his game left
- **THEN** his row carries a live Projection of 24.0

#### Scenario: Defence in progress
- **WHEN** a defence projected at 9.2 with a credit of 4 on the board has 8.0 points with half of its game left
- **THEN** its row carries a live Projection of 10.6

#### Scenario: Finished starter
- **WHEN** a starter's game is over
- **THEN** his row carries no live Projection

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

### Requirement: 2.2.4 Bracket details in finished playoff weeks
Each bracket game in a finished playoff week's file SHALL carry its bracket key, round, match, place and both teams' seeds, from Sleeper's bracket and the final regular-season standings.

**Rationale:** The bracket's seeds (2.12.6.1), its links (2.12.6.1.1) and the recap's final (2.13.1.7) read these fields.
**Traces to:** 2.2; 2.12.6.1
**Verified by:** Test: `tests/test_games_export.py::test_final_playoff_week_keeps_its_bracket`

#### Scenario: Dynasty quarterfinals final
- **WHEN** the dynasty league's week 15 is final
- **THEN** its file holds `winners-r1-m1` (seeds 4 and 5) and `winners-r1-m2` (seeds 3 and 6), both in round 1, each seed beside its own team

#### Scenario: Same key from live to final
- **WHEN** a visitor copies the link to a week 16 semifinal while the week is live and opens it after the week is final
- **THEN** the Week page opens that semifinal

#### Scenario: League final
- **WHEN** week 17 is final
- **THEN** the championship game carries place 1, and the week 17 recap holds the champion finding

### Requirement: 2.2.4.1 Byes in the finished first playoff week
The first playoff week's file SHALL list each bracket's two first-round byes, with their seeds, once the week is final.

**Rationale:** Seed 1's bye sits above round 1 and seed 2's below it (2.12.6.1.5); before this, the byes disappeared from the file when the week went final.
**Traces to:** 2.2.4; 2.12.6.1.5
**Verified by:** Test: `tests/test_games_export.py::test_final_first_playoff_week_lists_the_byes`

#### Scenario: Redraft week 15 final
- **WHEN** the redraft league's week 15 is final
- **THEN** its file lists the byes for seeds 1 and 2 of the championship bracket and of the toilet bowl
