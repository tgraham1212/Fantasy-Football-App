# week-page Specification

## Purpose

The Week tab of the redesigned site at `/next/`: every game of the shown week as a list, closest first, and one game at a time with both lineups and benches side by side, kept current while games are played.

## Requirements

### Requirement: 2.12 Week page
The Week tab at `/week.html` SHALL show every game of the shown week with both Managers, their scores and the win probability.

**Traces to:** 2; 9.9.6
**Verified by:** Test: `tests/layout/test_next_week.py::test_week_lists_every_game`

#### Scenario: Week 12 of the dynasty league
- **WHEN** a visitor opens `/week.html?league=dynasty&week=12`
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
Each game card SHALL show both Managers in their colours, each with points so far, one mark per starter by 2.12.1.1.1, and the projected final, plus a win bar with the win probability and the starter with the largest win probability added so far.

**Traces to:** 2.12.1; 9.9.5
**Verified by:** Test: `tests/layout/test_next_week.py::test_card_parts`

#### Scenario: Live card
- **WHEN** tg1212 leads CheefWiggum 45.8 to 41.2 with 3 of 8 starters played and Blake Corum at +35
- **THEN** the card shows both scores, 8 starter marks for tg1212 of which 5 are rings, both projected finals, the win bar at 57% and "Blake Corum +35"

### Requirement: 2.12.1.1.1 Starter marks
A game card's mark for a starter SHALL be, in his position's colour, a ring before his game, a filled dot pulsing in a cycle of 1 second (+/-0.2) while it is in progress, and a tick once it is over.

**Rationale:** Owner 2026-12-12 (Design Pass Mockup, variant C): a filled dot stood for both playing and finished.
**Traces to:** 2.12.1.1; 9.7
**Verified by:** Test: `tests/layout/test_next_week.py::test_starter_marks`

#### Scenario: Three states on one card
- **WHEN** a team has 2 starters finished, 2 playing and 4 yet to play
- **THEN** its card shows 2 ticks, 2 pulsing dots and 4 rings, in lineup order

### Requirement: 2.12.1.1.1.1 Starter marks under reduced motion
The pulsing starter mark SHALL hold still for a visitor whose device asks for reduced motion.

**Rationale:** WCAG 2.2 asks that motion can be turned off; the playing tag does the same (2.12.2.4.1).
**Traces to:** 2.12.1.1.1; 9.4.4
**Verified by:** Test: `tests/layout/test_next_week.py::test_starter_marks_hold_still_under_reduced_motion`

#### Scenario: Reduced motion
- **WHEN** a visitor with reduced motion set opens a live week
- **THEN** each playing starter's mark is a still filled dot, told from a finished starter's tick by its shape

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
Each starter's win probability added SHALL show as a bar from a centre line, blue to the right when he raised his Manager's win probability and red to the left when he lowered it, reaching full length at 15 points either way, with the number beside the centre line on the side opposite the bar.

**Rationale:** Most starters move a game by under 10 points; at 40 the bars were slivers (owner 2026-12-11).
**Traces to:** 2.12.2.1; 9.9.4
**Verified by:** Test: `tests/layout/test_next_week.py::test_wpa_bars_share_one_scale`

#### Scenario: Two starters
- **WHEN** one starter has +6 and another −15
- **THEN** the first bar runs 40% of the length to the right in blue with "+6" left of the centre line, and the second the full length to the left in red with "−15" right of the centre line

#### Scenario: Swing beyond the scale
- **WHEN** a starter has +22
- **THEN** his bar is full length and the number reads "+22"

### Requirement: 2.12.2.1.2 Names in the lineup columns
The lineup and bench columns SHALL show each Player's name by the Player name standard, at every tested width from 360 px.

**Traces to:** 2.12.2.1; 9.8
**Verified by:** Test: `tests/layout/test_next_week.py::test_lineup_names_follow_the_standard`

#### Scenario: Long name at 360 px
- **WHEN** "Marvin Harrison Jr." is wider than its column at 360 px
- **THEN** "M. Harrison Jr." shows, with the full name on hover, and no name is cut off

### Requirement: 2.12.2.2 Benches side by side
The game view SHALL show both teams' bench, IR and taxi groups in the same two columns as the starters, the bench group open and the IR and taxi groups folded, each Player with the week's points and his Projection.

**Traces to:** 2.12.2; 2.11
**Verified by:** Test: `tests/layout/test_next_week.py::test_benches_side_by_side`

#### Scenario: Open the IR group
- **WHEN** a visitor opens the IR group of a dynasty game
- **THEN** both teams' IR Players show side by side, and the taxi group stays folded

#### Scenario: Bench Player who has played
- **WHEN** a bench Player scored 8.1 against a Projection of 9.9
- **THEN** his row shows 8.1 with "Proj 9.9" under it

### Requirement: 2.12.2.2.1 IR not recorded
For a team whose week has no IR record, the game view SHALL say that IR was not recorded for that week in place of the IR group.

**Traces to:** 2.12.2.2; 2.11.2.1
**Verified by:** Test: `tests/layout/test_next_week.py::test_ir_not_recorded_note`

#### Scenario: Week 6 of 2026
- **WHEN** a visitor opens a week 6 game
- **THEN** the benches show the bench and taxi groups and a line saying IR was not recorded for week 6

### Requirement: 2.12.2.3 Ruled-out Player
In the game view, a starter, bench or taxi Player who carries the out mark and whose game has not kicked off SHALL show "Out" in place of his Projection.

**Rationale:** Owner decision 2026-12-11: "Out" tells a visitor more than a Projection of 0.
**Traces to:** 2.12.2; 2.11.4
**Verified by:** Test: `tests/layout/test_next_week.py::test_ruled_out_player_shows_out`

#### Scenario: Starter ruled out on Saturday
- **WHEN** a Sunday starter carries the out mark on Saturday
- **THEN** his row reads "Out" where the Projection stands for the other starters, and holds no number

### Requirement: 2.12.2.4 Playing tag
In a live week's game view, each starter, bench and taxi Player whose game is in progress SHALL carry a tag with a green dot and the quarter and clock of his game.

**Rationale:** The classic page shows the clock; the redesign showed a 6 px dot only (owner 2026-12-11).
**Traces to:** 2.12.2; 2.11.5
**Verified by:** Test: `tests/layout/test_next_week.py::test_playing_tag_shows_the_clock`

#### Scenario: Third quarter
- **WHEN** a starter's game is in the third quarter with 4:12 left
- **THEN** the tag beside his name reads "Q3 4:12" with a green dot

### Requirement: 2.12.2.4.1 Pulsing dot
The dot of the playing tag SHALL pulse in a cycle of 1 second (+/-0.2), and hold still for a visitor whose device asks for reduced motion.

**Rationale:** Motion separates playing from finished at a glance (owner 2026-12-11); WCAG 2.2 asks that motion can be turned off.
**Traces to:** 2.12.2.4; 9.4.4
**Verified by:** Test: `tests/layout/test_next_week.py::test_playing_dot_pulses_unless_reduced_motion`

#### Scenario: Reduced motion
- **WHEN** a visitor with reduced motion set opens a live game
- **THEN** each playing tag shows a still dot

### Requirement: 2.12.2.5 Final tag
In a live week's game view, each starter, bench and taxi Player whose game is over SHALL carry a "Final" tag, which a finished week leaves off.

**Rationale:** In a finished week every Player is final, so the tag would repeat on every row (owner 2026-12-11).
**Traces to:** 2.12.2
**Verified by:** Test: `tests/layout/test_next_week.py::test_final_tag_in_a_live_week_only`

#### Scenario: Thursday starter on Sunday
- **WHEN** a visitor opens a live game on Sunday
- **THEN** the Thursday starter carries "Final", and the same game opened after the week closes carries no tags

### Requirement: 2.12.2.6 Score shading
In the game view, each starter, bench and taxi Player's score SHALL have a green shade while his game is in progress and a neutral shade once it is over, and a dash with no shade before it.

**Rationale:** Owner 2026-12-11: shading for points in progress and finished, bench and taxi too.
**Traces to:** 2.12.2; 9.7
**Verified by:** Test: `tests/layout/test_next_week.py::test_scores_shaded_by_game_status`

#### Scenario: Three starters
- **WHEN** one starter has finished, one is playing and one plays on Monday
- **THEN** the first score has the neutral shade, the second the green shade, and the third is a dash

### Requirement: 2.12.2.7 Projection under the score
In the game view, each starter, bench and taxi Player's Projection SHALL show under his score in the same place and style in every state: the live Projection of 2.11.7 for a starter whose game is in progress, and the pregame Projection for every other row.

**Rationale:** Owner 2026-12-11: live with change.
**Traces to:** 2.12.2; 2.12.2.3; 2.11.7
**Verified by:** Test: `tests/layout/test_next_week.py::test_projection_under_every_score`

#### Scenario: Before and after kickoff
- **WHEN** a starter projected at 19.4 has not played, and later has finished with 14.3 points
- **THEN** "Proj 19.4" shows under a dash, and later under 14.3, at the same place

#### Scenario: Starter in progress
- **WHEN** a starter projected at 19.4 before kickoff is playing with a live Projection of 19.9
- **THEN** "Proj 19.9" shows under his score

#### Scenario: Bench Player in progress
- **WHEN** a bench Player projected at 9.9 is playing
- **THEN** "Proj 9.9" shows under his score

#### Scenario: Ruled-out Player
- **WHEN** a Player carries the out mark before his kickoff
- **THEN** "Out" shows by 2.12.2.3 and no Projection shows under his score

### Requirement: 2.12.2.7.1 Change from the pregame Projection
Beside a starter's live Projection, the game view SHALL show its change from his pregame Projection to one decimal place, with an up mark when it is higher and a down mark when it is lower.

**Rationale:** Owner 2026-12-11 chose "live with change" on the mockup.
**Traces to:** 2.12.2.7
**Verified by:** Test: `tests/layout/test_next_week.py::test_live_projection_shows_its_change`

#### Scenario: Ahead of pregame
- **WHEN** a starter's pregame Projection is 19.4 and his live Projection is 19.9
- **THEN** "Proj 19.9" shows with an up mark and 0.5

#### Scenario: Behind pregame
- **WHEN** a starter's pregame Projection is 10.8 and his live Projection is 8.9
- **THEN** "Proj 8.9" shows with a down mark and 1.9

### Requirement: 2.12.2.8 Chart once starters finish
Once both starting lineups of a live game are finished, the game view's chart SHALL show the kickoff score ranges with both scores marked, in place of the ranges of likely final scores.

**Rationale:** With both scores settled the live ranges are two spikes that say nothing (owner 2026-12-11).
**Traces to:** 2.12.2; 2.2.3
**Verified by:** Test: `tests/layout/test_next_week.py::test_chart_shows_kickoff_ranges_once_starters_finish`

#### Scenario: Unofficial game
- **WHEN** a game is in O1, O2 or O3
- **THEN** its chart shows the two kickoff ranges under the title used for a finished game, with both scores marked

### Requirement: 2.12.2.8.1 Forecast and final lines
On the game view's chart, each Forecast SHALL be a dashed line and each final or settled score a solid line, in the Manager's colour, with the Manager's name and the value on the line.

**Rationale:** Dashes now mean Forecast, so the name on the line tells the teams apart without colour (WCAG 1.4.1).
**Traces to:** 2.12.2.8; 9.9.5
**Verified by:** Test: `tests/layout/test_next_week.py::test_chart_lines_dashed_forecast_solid_final`

#### Scenario: Finished week
- **WHEN** Cory was forecast 102.2 and scored 126.3
- **THEN** a dashed line stands at 102.2 and a solid line at 126.3, both in Cory's colour, the solid line labelled "Cory 126.3"

#### Scenario: Before kickoff
- **WHEN** no starter has played
- **THEN** each team has one dashed line labelled with the Manager's name and Forecast

### Requirement: 2.12.2.9 Stat line
In the game view of a live or finished week, each starter, bench and taxi Player whose row carries a stat line (2.11.6) SHALL show it under his name, each stat as its amount and a short label, in the order of the row.

**Rationale:** A visitor sees how the points were scored without opening Sleeper (owner 2026-12-11).
**Traces to:** 2.12.2; 2.11.6
**Verified by:** Test: `tests/layout/test_next_week.py::test_stat_line_under_the_name`

#### Scenario: Running back in progress
- **WHEN** a starter's row carries 52 rushing yards, 2 receptions, 21 receiving yards and 1 receiving touchdown
- **THEN** "52 rush yd, 2 rec, 21 rec yd, 1 rec TD" shows under his name

#### Scenario: Finished week
- **WHEN** a visitor opens a game of finished week 13
- **THEN** each Player who played shows his stat line

#### Scenario: Player yet to play
- **WHEN** a Player's row carries no stat line
- **THEN** no stat line shows and his kickoff time stays under his name

### Requirement: 2.12.2.10 Live pill on the scoreboard
The game view's scoreboard SHALL carry a Live pill with the pulsing dot of 2.12.2.4.1 while the page is Live by 9.9.9 and a starter of either team is in progress.

**Rationale:** The mockup's scoreboard said Live; the built page said it only in the page title (owner 2026-12-11).
**Traces to:** 2.12.2; 9.9.9; 2.12.2.4.1
**Verified by:** Test: `tests/layout/test_next_week.py::test_scoreboard_live_pill`

#### Scenario: Starter playing
- **WHEN** a visitor opens a game with a starter in the third quarter
- **THEN** the scoreboard shows the Live pill

#### Scenario: Starters finished
- **WHEN** both starting lineups of a game are finished
- **THEN** the scoreboard shows no Live pill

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
The page title SHALL carry the Live badge while the shown week is the current week and the rule of 9.9.9 marks it Live.

**Rationale:** One Live rule across the redesign, from the NFL scoreboard (owner 2026-11-29).
**Traces to:** 2.12.4; 9.9.9
**Verified by:** Test: `tests/layout/test_next_week.py::test_live_badge`

#### Scenario: Between slates
- **WHEN** every NFL game of the week is final or scheduled
- **THEN** the title shows no Live badge

#### Scenario: An earlier week
- **WHEN** a visitor opens week 11 while week 12's games are in progress
- **THEN** week 11's title shows no Live badge

### Requirement: 2.12.4.2 Time of the data
The page SHALL show the time its data was generated, to the minute, in the visitor's time zone.

**Rationale:** A refresh can fail or run late (canvas board R4-WeekStates, "Out of date").
**Traces to:** 2.12.4
**Verified by:** Test: `tests/layout/test_next_week.py::test_time_of_the_data`

#### Scenario: Data from 2:14 pm
- **WHEN** the shown data was generated at 19:14 UTC and the visitor is on Eastern time
- **THEN** the page says it was updated at 2:14 PM

### Requirement: 2.12.4.3 Change highlight
When a live update changes a Player's points, a team's score or a team's total on the game view or the week's game cards, the page SHALL highlight the changed number for 4 seconds (+/-0.5), green when it rose and red when it fell, then return it to its usual look.

**Rationale:** Owner 2026-12-12: two colours, 4 seconds.
**Traces to:** 2.12.4; 9.7
**Verified by:** Test: `tests/layout/test_next_week.py::test_changed_numbers_are_highlighted`

#### Scenario: Catch during a game
- **WHEN** a live bundle raises a starter from 9.7 to 11.6 and his team from 63.6 to 65.5 while a visitor reads that game
- **THEN** his points box, his team's score and his team's total are highlighted green for 4 seconds

#### Scenario: Defence allows a touchdown
- **WHEN** a live bundle lowers a defence from 8.0 to 5.0
- **THEN** its points box and its team's score are highlighted red

#### Scenario: Another game's card
- **WHEN** a live bundle raises a team's score in a game the visitor has not opened
- **THEN** that team's score on its game card is highlighted green

### Requirement: 2.12.4.3.1 Stat line highlighted with its points
A Player's stat line SHALL take the highlight of 2.12.4.3 in the same colour and for the same time as his points when both changed in one update.

**Rationale:** The stat line says what just happened (owner 2026-12-12).
**Traces to:** 2.12.4.3; 2.12.2.9
**Verified by:** Test: `tests/layout/test_next_week.py::test_changed_numbers_are_highlighted`

#### Scenario: Catch during a game
- **WHEN** an update changes a starter's line from "5 rec, 72 rec yd" to "6 rec, 86 rec yd" and raises his points
- **THEN** the stat line's text is highlighted green with his points box

### Requirement: 2.12.4.3.2 Highlight on an update only
The highlight of 2.12.4.3 SHALL show only for a change between the data on screen and a newer update of the same week and league.

**Rationale:** Opening the page or stepping to another game changes every number on screen without anything having happened.
**Traces to:** 2.12.4.3
**Verified by:** Test: `tests/layout/test_next_week.py::test_no_highlight_without_an_update`

#### Scenario: First load
- **WHEN** a visitor opens a live game
- **THEN** no number is highlighted

#### Scenario: Step to the next game
- **WHEN** a visitor steps from one game to the next
- **THEN** no number is highlighted

### Requirement: 2.12.4.3.3 Still highlight for reduced motion
For a visitor whose device asks for reduced motion, the highlight of 2.12.4.3 SHALL hold one colour for its 4 seconds and return in one step.

**Rationale:** WCAG 2.2 asks that motion can be turned off; the change still needs to be seen.
**Traces to:** 2.12.4.3; 9.4.4
**Verified by:** Test: `tests/layout/test_next_week.py::test_highlight_holds_still_for_reduced_motion`

#### Scenario: Reduced motion
- **WHEN** a visitor with reduced motion set receives an update that raises a starter's points
- **THEN** his points box holds the green highlight without fading and returns to its usual look after 4 seconds

### Requirement: 2.12.4.3.4 Values that change quietly
The live Projection, the win probability, the game clock and the win probability added bars SHALL take their new values on a live update without the highlight of 2.12.4.3.

**Rationale:** These move a little on every refresh; highlighting them would light up every playing row each time (owner 2026-12-12).
**Traces to:** 2.12.4.3
**Verified by:** Test: `tests/layout/test_next_week.py::test_changed_numbers_are_highlighted`

#### Scenario: Clock runs
- **WHEN** an update moves a starter's clock from Q3 4:12 to Q3 1:30 and his live Projection from 19.9 to 19.6 with his points unchanged
- **THEN** his row shows the new clock and Projection and nothing in it is highlighted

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

### Requirement: 2.12.6.1.4 Meaningful bracket games
The bracket SHALL leave out the championship bracket's 5th place game and the toilet bowl's 3rd and 5th place games, keeping every consolation game.

**Rationale:** Meaningful games only (owner 2026-11-29); the same rule as the league records' meaningful games (4.8.1).
**Traces to:** 2.12.6.1; 4.8.1
**Verified by:** Test: `tests/layout/test_next_season.py::test_past_bracket`

#### Scenario: Dynasty 2024
- **WHEN** the 2024 bracket is drawn
- **THEN** its championship semifinal column holds the two semifinals and no 5th place game, and its consolation bracket keeps its 5th place game

### Requirement: 2.12.6.1.5 First-round byes
In each bracket's first round, seed 1's bye SHALL sit above the games and seed 2's bye below them.

**Rationale:** Seed 1 meets the lowest seed left and seed 2 the other; the byes frame the round (owner 2026-11-29).
**Traces to:** 2.12.6.1
**Verified by:** Test: `tests/layout/test_next_season.py::test_past_bracket`

#### Scenario: Quarterfinals
- **WHEN** a bracket's first round is drawn
- **THEN** the round reads seed 1's bye, the 4 v 5 and 3 v 6 games, then seed 2's bye

### Requirement: 2.12.6.1.6 Third place and toilet bowl marks
The bracket SHALL mark the 3rd place game's winner in bronze and, in a toilet-bowl league, the toilet bowl final's lower scorer as the toilet bowl winner.

**Rationale:** Bronze marks 3rd (colour roles); in a toilet bowl the lower scorer advances, so its final's lower scorer finishes last (owner 2026-11-29).
**Traces to:** 2.12.6.1; 9.9.4
**Verified by:** Test: `tests/layout/test_next_season.py::test_past_bracket`

#### Scenario: Redraft 2024
- **WHEN** kjern17 beats micaelaconnors 137.4 to 117.6 for 3rd and TateFM scores 78.4 to shanhynes's 118.2 in the toilet bowl final
- **THEN** kjern17's bracket row is bronze with "3rd Place" and TateFM's carries "Toilet Bowl"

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

### Requirement: 2.12.7.4.1 Record line links to the Record Book
The recap's record line SHALL link to the History Record Book showing that record's category.

**Rationale:** Carried from next-week-final: the record line gains its link once History exists (owner, 2026-11-29).
**Traces to:** 2.12.7.4; 4.14.6
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_record_band`

#### Scenario: Week 11
- **WHEN** a visitor follows the week 11 record line about Jdeguire's 38.7
- **THEN** the History Record Book opens on Lowest score

### Requirement: 2.12.7.5 Season table
The recap SHALL show every Manager's points in each regular-season week played through the recap's week, shaded by that week's rank from blue for the most to red for the fewest with a won or lost mark, the opponent's name in a dashed cell for each later regular-season week, and each Manager's record and points for.

**Rationale:** Owner 2026-12-12: as on Season (1.6.6).
**Traces to:** 2.12.7; 2.13.8; 4.10.2
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_season_table`

#### Scenario: Week 11
- **WHEN** a visitor opens week 11
- **THEN** the table has a row for each of the 12 Managers with 11 shaded week cells and 3 dashed cells, Jdeguire's week 11 cell holds 39 in the deepest red with a lost mark, and the table scrolls inside its own box at 360 px

#### Scenario: Week 3
- **WHEN** a visitor opens week 3 of a 14-week regular season
- **THEN** each row has 3 shaded cells and 11 dashed cells naming the opponents of weeks 4 to 14

### Requirement: 2.12.7.5.1 Season table columns kept in view
While the season table's week columns scroll inside its box, its Manager column and its Record and Points columns SHALL stay in view.

**Rationale:** With the top Players beside it, the table no longer fits 1280 px; the totals must not scroll away (owner 2026-12-12, the Season page's version).
**Traces to:** 2.12.7.5
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_season_table`

#### Scenario: Scrolled to week 14
- **WHEN** a visitor at 1280 px scrolls the week 3 table to its last column
- **THEN** the Manager names on its left and the Record and Points on its right are still in view

### Requirement: 2.12.7.6 Top Players
At 1000 px and wider the recap SHALL show beside the season table the week's top 3 Players at each position of the league's leaders file, each with his points and his Manager's name, followed by "Bench" for a Player not started, or "Free agent".

**Rationale:** Owner 2026-12-12 (Design Pass Mockup): all Players, beside the table, benched and free agent Players tagged.
**Traces to:** 2.12.7; 6.4.3.1; 6.4.3.1.3
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_top_players`

#### Scenario: Week 13
- **WHEN** a visitor opens week 13 of the redraft league at 1280 px
- **THEN** a list beside the season table holds 3 Players each for QB, RB, WR, TE, K and DEF, each with points and a Manager's name, Bench or Free agent

### Requirement: 2.12.7.6.1 Top Players below 1000 px
Below 1000 px the recap SHALL show the top Players of 2.12.7.6 under the season table.

**Rationale:** Beside a table that already scrolls, a rail would leave no room on a phone.
**Traces to:** 2.12.7.6
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_top_players`

#### Scenario: 390 px
- **WHEN** a visitor opens week 13 at 390 px
- **THEN** the top Players sit under the season table and the page does not scroll sideways

### Requirement: 2.12.7.6.2 Top Players in the margin
At 1960 px and wider the recap SHALL show the top Players of 2.12.7.6 in the right margin outside the 1400 px page column, level with the season table, with the season table at the column's full width.

**Rationale:** Owner 2026-12-13: beside the table inside the column, the taller list pushed the games down; a wide window has room for it in the margin.
**Traces to:** 2.12.7.6
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_top_players`

#### Scenario: 2340 px
- **WHEN** a visitor opens week 13 at 2340 px
- **THEN** the top Players sit right of the page column, level with the season table, the games start under the season table and the page does not scroll sideways

### Requirement: 2.12.8 Tug of war win bar
The win bar of each game card and game view SHALL show the two Managers' colours meeting at the win probability, with a knot where they meet, a mark at 50%, and each Manager's name and percentage at its end.

**Rationale:** Blue and red mean better and worse (9.9.4), not two teams; names at the ends cover two Managers with alike colours (owner 2026-12-11).
**Traces to:** 2.12; 9.9.5
**Verified by:** Test: `tests/layout/test_next_week.py::test_win_bar_is_a_tug_of_war`

#### Scenario: Leading at 71%
- **WHEN** Cory has a 71% win probability against Jake
- **THEN** Cory's colour fills the left 71% of the bar, the knot sits at 71%, and the ends read "Cory 71%" and "29% Jake"

#### Scenario: Finished week
- **WHEN** a visitor opens a finished game that Cory entered at 78%
- **THEN** the bar stands at 78%, the win probability at kickoff

### Requirement: 2.12.8.1 Win bar moves on an update
When a live update changes a game's win probability, the knot and the segments of its tug of war bar SHALL move to the new place over 0.7 seconds (+/-0.2), and at once for a visitor whose device asks for reduced motion.

**Rationale:** The bar's move shows which way the game swung without another flash (owner 2026-12-12).
**Traces to:** 2.12.8; 2.12.4
**Verified by:** Test: `tests/layout/test_next_week.py::test_win_bar_moves_on_an_update`

#### Scenario: Swing of two points
- **WHEN** an update moves a game's win probability from 71% to 73%
- **THEN** the knot travels from 71% to 73% of the bar's length in 0.7 seconds
