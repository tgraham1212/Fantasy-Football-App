# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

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

### Requirement: 2.12.8.1 Win bar moves on an update
When a live update changes a game's win probability, the knot and the segments of its tug of war bar SHALL move to the new place over 0.7 seconds (+/-0.2), and at once for a visitor whose device asks for reduced motion.

**Rationale:** The bar's move shows which way the game swung without another flash (owner 2026-12-12).
**Traces to:** 2.12.8; 2.12.4
**Verified by:** Test: `tests/layout/test_next_week.py::test_win_bar_moves_on_an_update`

#### Scenario: Swing of two points
- **WHEN** an update moves a game's win probability from 71% to 73%
- **THEN** the knot travels from 71% to 73% of the bar's length in 0.7 seconds
