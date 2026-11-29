# week-page Specification

## Purpose

The Week tab of the redesigned site at `/next/`: every game of the shown week as a list, closest first, and one game at a time with both lineups and benches side by side, kept current while games are played.

## Requirements

### Requirement: 2.12 Week page
The Week tab at `/next/` SHALL show every game of the shown week with both Managers, their scores and the win probability.

**Traces to:** 2; 9.9.6
**Verified by:** Test: `tests/layout/test_next_week.py::test_week_lists_every_game`

#### Scenario: Week 12 of the dynasty league
- **WHEN** a visitor opens `/next/week.html?league=dynasty&week=12`
- **THEN** the page lists all 6 games of week 12, each with both Managers, their scores and a win probability

### Requirement: 2.12.1 Closest game first
The game list SHALL order the games by how close the win probability is to 50%, closest first, and re-order them on each update.

**Rationale:** The closest games are the ones a visitor follows (decision "Closest game first").
**Traces to:** 2.12
**Verified by:** Test: `tests/layout/test_next_week.py::test_games_sorted_closest_first`

#### Scenario: A game tightens
- **WHEN** an update moves a game from 70% to 52% while the first card shows 57%
- **THEN** that game moves to the top of the list

### Requirement: 2.12.1.1 Game cards
Each game card SHALL show both Managers in their colours, each with points so far, one dot per starter filled once his game has started, and the projected final, plus a win bar with the win probability and the starter with the largest win probability added so far.

**Traces to:** 2.12.1; 9.9.5
**Verified by:** Test: `tests/layout/test_next_week.py::test_card_parts`

#### Scenario: Live card
- **WHEN** tg1212 leads CheefWiggum 45.8 to 41.2 with 3 of 8 starters played and Blake Corum at +35
- **THEN** the card shows both scores, 3 filled and 5 open dots for tg1212, both projected finals, the win bar at 57% and "Blake Corum +35"

### Requirement: 2.12.2 Game view
Opening a game SHALL show its scoreboard, both lineups, both benches, each team's lineup choices and the range of likely final scores.

**Traces to:** 2.12
**Verified by:** Test: `tests/layout/test_next_week.py::test_game_view_sections`

#### Scenario: Open a game
- **WHEN** a visitor opens the tg1212 and CheefWiggum game
- **THEN** the view shows the scoreboard with both records and Playoff Forecasts, both lineups, both benches, both lineup choices and the score ranges

### Requirement: 2.12.2.1 Lineups side by side
The game view SHALL show the two starting lineups in mirrored columns, one row per lineup slot with the slot named between them, each starter with his points, Projection, kickoff time or playing mark, and win probability added.

**Rationale:** The owner chose the side-by-side matchup that most fantasy apps use (canvas board PH-Week, W1).
**Traces to:** 2.12.2; 2.9
**Verified by:** Test: `tests/layout/test_next_week.py::test_lineups_side_by_side`

#### Scenario: Flex row
- **WHEN** tg1212 starts Derrick Henry at flex and CheefWiggum starts Zach Charbonnet there
- **THEN** one row shows Derrick Henry on the left, FLX in the middle and Zach Charbonnet on the right

### Requirement: 2.12.2.1.1 Win probability added bars
Each starter's win probability added SHALL show as a bar from a centre line, blue to the right when he raised his Manager's win probability and red to the left when he lowered it, on one scale reaching full length at 40 points either way.

**Traces to:** 2.12.2.1; 9.9.4
**Verified by:** Test: `tests/layout/test_next_week.py::test_wpa_bars_share_one_scale`

#### Scenario: Two starters
- **WHEN** one starter has +20 and another −40
- **THEN** the first bar runs half the length to the right in blue and the second the full length to the left in red

### Requirement: 2.12.2.1.2 Names in the lineup columns
The lineup and bench columns SHALL show each Player's name by the Player name standard, at every tested width from 360 px.

**Traces to:** 2.12.2.1; 9.8
**Verified by:** Test: `tests/layout/test_next_week.py::test_lineup_names_follow_the_standard`

#### Scenario: Long name at 360 px
- **WHEN** "Marvin Harrison Jr." is wider than its column at 360 px
- **THEN** "M. Harrison Jr." shows, with the full name on hover, and no name is cut off

### Requirement: 2.12.2.2 Benches side by side
The game view SHALL show both teams' bench, IR and taxi groups in the same two columns as the starters, the bench group open and the IR and taxi groups folded, each Player with the week's points, or his Projection before his game.

**Traces to:** 2.12.2; 2.11
**Verified by:** Test: `tests/layout/test_next_week.py::test_benches_side_by_side`

#### Scenario: Open the IR group
- **WHEN** a visitor opens the IR group of a dynasty game
- **THEN** both teams' IR Players show side by side, and the taxi group stays folded

### Requirement: 2.12.2.2.1 IR not recorded
For a team whose week has no IR record, the game view SHALL say that IR was not recorded for that week in place of the IR group.

**Traces to:** 2.12.2.2; 2.11.2.1
**Verified by:** Test: `tests/layout/test_next_week.py::test_ir_not_recorded_note`

#### Scenario: Week 6 of 2026
- **WHEN** a visitor opens a week 6 game
- **THEN** the benches show the bench and taxi groups and a line saying IR was not recorded for week 6

### Requirement: 2.12.3 Layout by width
The page SHALL show the game list beside the open game at 1000 px and wider, and the list or one game at a time below 1000 px.

**Rationale:** Two panes need about 1000 px; the phone layout (canvas board PH-Week, W1) gives each its own page.
**Traces to:** 2.12; 9.9
**Verified by:** Test: `tests/layout/test_next_week.py::test_layout_by_width`

#### Scenario: Phone
- **WHEN** a visitor at 390 px taps a game card
- **THEN** the game fills the page and the list is hidden until "All games" is tapped

### Requirement: 2.12.3.1 Game in the address
The open game SHALL be named in the page address, so that a shared link opens that game and the browser's Back button returns to the list.

**Traces to:** 2.12.3
**Verified by:** Test: `tests/layout/test_next_week.py::test_game_in_the_address`

#### Scenario: Shared link
- **WHEN** a visitor opens `week.html?league=dynasty&week=12&game=8-12`
- **THEN** the tg1212 and CheefWiggum game is open

### Requirement: 2.12.3.2 Step between games
Below 1000 px the game view SHALL offer an "All games" link back to the list and previous and next buttons that step through the games in list order.

**Traces to:** 2.12.3
**Verified by:** Test: `tests/layout/test_next_week.py::test_step_between_games`

#### Scenario: Next game
- **WHEN** a visitor on the first game taps next
- **THEN** the second game in the list opens, and its position shows as "Game 2 of 6"

### Requirement: 2.12.4 Live updates
When the update check brings newer data, the page SHALL redraw with it within 2 seconds, keeping the open game and the scroll position.

**Traces to:** 2.12; 5.3
**Verified by:** Test: `tests/layout/test_next_week.py::test_live_bundle_redraws_in_place`

#### Scenario: Touchdown during a game
- **WHEN** a live bundle raises Blake Corum from 29.5 to 35.5 while a visitor reads that game
- **THEN** within 2 seconds the view shows 35.5, the same game stays open and the page does not jump

### Requirement: 2.12.4.1 Live badge
The page title SHALL carry the Live badge while any game of the shown week has a Player playing, by the same rule as the timeline.

**Traces to:** 2.12.4; 9.9.7
**Verified by:** Test: `tests/layout/test_next_week.py::test_live_badge`

#### Scenario: Between slates
- **WHEN** every game of the week is paused between slates
- **THEN** the title shows no Live badge

### Requirement: 2.12.4.2 Time of the data
The page SHALL show the time its data was generated, to the minute, in the visitor's time zone.

**Rationale:** A refresh can fail or run late (canvas board R4-WeekStates, "Out of date").
**Traces to:** 2.12.4
**Verified by:** Test: `tests/layout/test_next_week.py::test_time_of_the_data`

#### Scenario: Data from 2:14 pm
- **WHEN** the shown data was generated at 19:14 UTC and the visitor is on Eastern time
- **THEN** the page says it was updated at 2:14 PM

### Requirement: 2.12.5 Game state chips
Each game card and game view SHALL carry the chips of its card state: "Bench playing" in L2 and O2, "Bench to play" in O1, "Unofficial" in O1, O2 and O3, and the next kickoff time in P1 and P2.

**Traces to:** 2.12; 2.10
**Verified by:** Test: `tests/layout/test_next_week.py::test_state_chips`

#### Scenario: Starters done, bench playing
- **WHEN** a game is in O2
- **THEN** its card and view show the Unofficial and Bench playing chips

### Requirement: 2.12.5.1 Weeks not yet started
For a week whose games have not started, the page SHALL show each game's Forecast win probability, projected scores and score ranges, with no starter dots and no points.

**Traces to:** 2.12.5; 2.3
**Verified by:** Test: `tests/layout/test_next_week.py::test_week_not_started`

#### Scenario: Week 14
- **WHEN** a visitor opens week 14 during week 12
- **THEN** each card shows projected scores and a Forecast win probability, and no dots

### Requirement: 2.12.5.2 Finished weeks
For a finished week, the game list SHALL show each game's final scores, ordered by how close its win probability at kickoff was to 50%, with an Upset tag on a game the winner entered below 50%.

**Traces to:** 2.12.5; 2.5
**Verified by:** Test: `tests/layout/test_next_week.py::test_finished_week_results`

#### Scenario: Week 11
- **WHEN** a visitor opens week 11
- **THEN** the tg1212 and KingDso game shows 86.0 to 80.0 with an Upset tag, as tg1212 entered at 48%

### Requirement: 2.12.6 Playoff weeks
In a playoff week the game list SHALL group the games under Playoffs, Toilet bowl and Consolation, as the league's brackets have them, with a card for each team on a bye.

**Traces to:** 2.12; 9.9.7.1
**Verified by:** Test: `tests/layout/test_next_week.py::test_playoff_week_groups`

#### Scenario: Week 15
- **WHEN** a visitor opens week 15 of the dynasty league
- **THEN** the list shows the Playoffs games with bye cards for seeds 1 and 2, then the other brackets' games
