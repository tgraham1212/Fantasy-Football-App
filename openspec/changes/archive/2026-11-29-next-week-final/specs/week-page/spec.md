# Spec Delta

## MODIFIED Requirements

### Requirement: 2.12.3 Layout by width
The page SHALL show the game list beside the open game at 1000 px and wider, with a finished week's list as one row of result cards above the open game, and the list or one game at a time below 1000 px.

**Rationale:** Two panes need about 1000 px; the phone layout (canvas board PH-Week, W1) gives each its own page. A finished week puts its recap first and gives the game the full width under a row of results (board R4-WeekFinal).
**Traces to:** 2.12; 9.9
**Verified by:** Test: `tests/layout/test_next_week.py::test_layout_by_width`; Test: `tests/layout/test_next_week_final.py::test_results_row_above_the_game`

#### Scenario: Phone
- **WHEN** a visitor at 390 px taps a game card
- **THEN** the game fills the page and the list is hidden until "All games" is tapped

#### Scenario: Finished week on a desktop
- **WHEN** a visitor at 1280 px opens week 11
- **THEN** the six result cards sit in one row above the open game, which spans the page width, and the row stays in view while the game scrolls

## ADDED Requirements

### Requirement: 2.12.7 Finished-week recap
For a finished week with a recap file, the Week page SHALL show the recap above the games: the lead story and the awards beside the Forecast movement at 1000 px and wider, then the two stories, the record line and the season table.

**Rationale:** Once a week is final, the recap on top and the games below (decision "Week holds Games and Recap", board R4-WeekFinal).
**Traces to:** 2.12; 2.13
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_recap_above_the_games`

#### Scenario: Week 11
- **WHEN** a visitor opens week 11 of the dynasty league
- **THEN** at 1280 px the lead story and awards fill the left of the top and the movement chart the right, then two stories, the record line and the season table, with the results below them under "The games"

### Requirement: 2.12.7.1 Recap being written
A finished week without a recap file SHALL show a line saying its recap is being written, in the recap's place.

**Rationale:** The page states "Final, recap on the way" (board R4-WeekStates).
**Traces to:** 2.12.7
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_recap_being_written`

#### Scenario: No file yet
- **WHEN** week 11 is final and its recap file cannot be loaded
- **THEN** the recap's place says the recap is being written, and the results show below it

### Requirement: 2.12.7.2 Award cards
Each award SHALL show its name, its value (with the Player's name for Best Player and Costliest Player) and its Manager in the Manager's colour, with a League record tag in gold and a Season best tag in silver.

**Rationale:** Gold marks league records and champions, silver season bests (owner, round 3).
**Traces to:** 2.12.7; 9.9.5
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_award_cards_and_tags`

#### Scenario: A league record
- **WHEN** week 11's Lowest score award carries the League record tag
- **THEN** its card shows 38.7, Jdeguire in Jdeguire's colour, and a gold League record tag, and the Best Player card reads "Dak Prescott 37.9"

### Requirement: 2.12.7.3 Forecast movement chart
In a regular-season week the recap SHALL draw each Manager's Playoff Forecast before and after the week as a grey and a white dot joined by a line, blue for a rise and red for a fall, ordered by the after value, with a dashed line below the last playoff place.

**Rationale:** The movement chart is the site's signature chart (owner, round 3).
**Traces to:** 2.12.7; 9.9.8; 2.13.5
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_movement_chart`

#### Scenario: Week 11
- **WHEN** Z28kid86 went from 56% to 84% in week 11 and the league has 6 playoff places
- **THEN** Z28kid86's row joins a grey dot at 56% and a white dot at 84% with a blue line, and a dashed line sits between the 6th and 7th rows

### Requirement: 2.12.7.4 Record line
In a week that set a league weekly record, the recap SHALL give one line with a gold League record tag, that record, and how many of the league's weekly records the current season now holds.

**Rationale:** Board R4-WeekFinal puts the records in one gold line under the stories; a week without a new record has no line (owner, 2026-11-29).
**Traces to:** 2.12.7; 2.13.4
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_record_band`

#### Scenario: Week 11
- **WHEN** week 11 set the league's lowest score and the season holds five weekly records
- **THEN** the line shows a gold League record tag and reads "Jdeguire's 38.7 is the lowest score in league history. This season now holds five of the league's weekly records."

#### Scenario: No record that week
- **WHEN** week 10 set no league weekly record
- **THEN** the week 10 recap has no record line

### Requirement: 2.12.7.5 Season table
The recap SHALL show every Manager's points in each week of the season so far, shaded by that week's rank from blue for the most to red for the fewest, with a won or lost mark on each week, and each Manager's record and points for.

**Rationale:** The heat table reads well at a glance (owner, round 2).
**Traces to:** 2.12.7; 2.13.8
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_season_table`

#### Scenario: Week 11
- **WHEN** a visitor opens week 11
- **THEN** the table has a row for each of the 12 Managers with 11 week cells, Jdeguire's week 11 cell holds 39 in the deepest red with a lost mark, and the table scrolls inside its own box at 360 px

### Requirement: 2.12.6.1 Playoff bracket
In a playoff week the Week page SHALL draw the championship bracket by round, each team with its seed and either its final score once the game is played or its Forecast to reach that round before.

**Rationale:** Playoff weeks get brackets (board R4-Playoffs).
**Traces to:** 2.12.6; 9.9.7.1
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_championship_bracket`

#### Scenario: Week 15 before seeds lock
- **WHEN** a visitor opens week 15 of the dynasty league while week 12 is live
- **THEN** the bracket shows the quarterfinals with seeds 3 to 6 and each team's Forecast to make the playoffs, byes for seeds 1 and 2, the semifinals and final with each team's Forecast to reach them, and each projected game with how often its pairing happens in the Forecasts

### Requirement: 2.12.6.1.1 Bracket games open the game
Each game in the bracket SHALL link to that game on the Week page, as its card does.

**Traces to:** 2.12.6.1; 2.12.3.1
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_bracket_game_opens_the_game`

#### Scenario: A semifinal
- **WHEN** a visitor opens week 15 and selects the week 16 semifinal between Gixxersean1 and corygraham12
- **THEN** the page shows week 16 with that game open

### Requirement: 2.12.6.1.2 Title line and champion
The bracket SHALL list the three most likely champions with their Forecast before the final is played, and the champion's card in gold after it.

**Rationale:** Gold marks champions (owner, round 3).
**Traces to:** 2.12.6.1
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_title_line_and_champion`

#### Scenario: After the final
- **WHEN** Gixxersean1 wins the week 17 final
- **THEN** Gixxersean1's bracket card is gold and the title line is gone

### Requirement: 2.12.6.1.3 Second bracket
The bracket SHALL draw the league's consolation bracket or toilet bowl once its games are in the week files, under its own heading.

**Rationale:** The week files hold those games once Sleeper schedules them; before that, the page shows only the championship bracket.
**Traces to:** 2.12.6.1; 2.12.6
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_second_bracket`

#### Scenario: Redraft week 15 played
- **WHEN** the redraft league's week 15 toilet bowl games are final
- **THEN** a Toilet bowl bracket shows them with their seeds and final scores under the championship bracket
