# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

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
In the game view, each starter, bench and taxi Player's pregame Projection SHALL show under his score, in the same place and style whether his game is ahead, in progress or over.

**Rationale:** Owner 2026-12-11: the score and the Projection sit in separate places, which is distinction enough.
**Traces to:** 2.12.2; 2.12.2.3
**Verified by:** Test: `tests/layout/test_next_week.py::test_projection_under_every_score`

#### Scenario: Before and after kickoff
- **WHEN** a starter projected at 19.4 has not played, and later has 14.3 points
- **THEN** "Proj 19.4" shows under a dash, and later under 14.3, at the same place

#### Scenario: Ruled-out Player
- **WHEN** a Player carries the out mark before his kickoff
- **THEN** "Out" shows by 2.12.2.3 and no Projection shows under his score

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
