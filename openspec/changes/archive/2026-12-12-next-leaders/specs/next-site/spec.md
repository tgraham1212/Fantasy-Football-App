# Spec Delta

## ADDED Requirements

### Requirement: 9.9.12 Leaders strip
At 1000 px and wider, every page at `/next/` SHALL show under its header a strip of the shown league's leaders file: each position's 5 leaders with rank, name and points, the positions in the order QB, RB, WR, TE, K, DEF.

**Rationale:** The owner's sports-channel ticker idea (2026-12-12, Design Pass Mockup); below 1000 px the strip is left off (owner 2026-12-12).
**Traces to:** 9.9; 6.4.3.1
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_strip_on_every_page`

#### Scenario: Season page at 1280 px
- **WHEN** a visitor opens Season in the dynasty league at 1280 px during week 14
- **THEN** a strip under the header lists 5 leaders each for QB, RB, WR, TE and DEF with their points

#### Scenario: Tablet
- **WHEN** a visitor opens any `/next/` page at 768 px
- **THEN** no leaders strip shows

### Requirement: 9.9.12.1 Week, then season
The strip SHALL scroll through the current week's leaders once, then turn its label over to the season's leaders and scroll through them once, and repeat, at 80 px a second (+/-10).

**Rationale:** Owner 2026-12-12: "Week flips to Season. Season scrolls through. Season flips to week."
**Traces to:** 9.9.12
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_week_then_season`

#### Scenario: One cycle
- **WHEN** the strip has shown the last of the week's defences
- **THEN** its label reads the season's leaders and the season's quarterbacks start to scroll in

### Requirement: 9.9.12.1.1 Season only before kickoff
Before the first game of the current week kicks off, and in the off-season, the strip SHALL show the season's leaders without turning over.

**Rationale:** A week with no games played has no leaders; in the off-season the season is the last one played.
**Traces to:** 9.9.12.1
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_season_only_before_kickoff`

#### Scenario: Wednesday
- **WHEN** a visitor opens Home on the Wednesday before week 14's first game
- **THEN** the strip's label reads the season's leaders and stays so after a full pass

### Requirement: 9.9.12.2 Strip stops and pauses
The strip SHALL stop moving while the pointer is over it or keyboard focus is in it, and carry a pause button of at least 48 x 48 px whose choice holds on every page until the browser tab closes.

**Rationale:** WCAG 2.2 success criterion 2.2.2 (Pause, Stop, Hide) for moving content that lasts over 5 seconds; Material Design 3 touch targets.
**Traces to:** 9.9.12; 9.4.4
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_strip_stops_and_pauses`

#### Scenario: Paused, then another page
- **WHEN** a visitor pauses the strip on Home and opens Season
- **THEN** the strip on Season is still and its button offers Play

### Requirement: 9.9.12.3 Label switches the list
The strip's label SHALL be a button that turns the strip to the other list at once.

**Rationale:** A visitor who wants the season's leaders need not wait a full pass (Design Pass Mockup).
**Traces to:** 9.9.12; 9.9.12.1
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_label_switches_the_list`

#### Scenario: Press the label
- **WHEN** a visitor presses the label while the week's running backs scroll
- **THEN** the strip shows the season's leaders from the quarterbacks

### Requirement: 9.9.12.4 Still under reduced motion
For a visitor whose device asks for reduced motion the strip SHALL hold still, with no movement, turn or animation, and with a list that scrolls by hand.

**Rationale:** WCAG 2.2 success criterion 2.3.3; the label button still switches lists.
**Traces to:** 9.9.12; 9.4.4
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_still_under_reduced_motion`

#### Scenario: Reduced motion
- **WHEN** a visitor with reduced motion set waits 60 seconds on Home
- **THEN** the strip is where it started and its label has not changed

### Requirement: 9.9.12.5 Where a leader is, on the strip
Each leader on the strip SHALL carry a dot in his Manager's colour, or a hollow gold dot for a free agent, and a tooltip naming his Manager with "on the bench" for a Player not started, or "Free agent".

**Rationale:** Owner 2026-12-12: free agents and benched Players tagged as such.
**Traces to:** 9.9.12; 6.4.3.1.3; 9.9.5
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_where_a_leader_is`

#### Scenario: A free agent
- **WHEN** a free agent is the week's third quarterback
- **THEN** his entry carries a hollow gold dot and the tooltip "Free agent"

### Requirement: 9.9.12.6 Strip follows live updates
The strip SHALL take its lists from the newest data the page has, the live bundle included, and redraw when a live update arrives without restarting its pass.

**Rationale:** Owner 2026-12-12: the strip is live.
**Traces to:** 9.9.12; 5.2.3.2
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_strip_follows_live_updates`

#### Scenario: A new leader mid-pass
- **WHEN** a live update puts a new running back first while the strip shows the week's wide receivers
- **THEN** the running backs' group, when next shown, lists him first, and the wide receivers keep scrolling from where they were
