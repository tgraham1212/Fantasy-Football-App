# Spec Delta

## MODIFIED Requirements

### Requirement: 2.12.1.1 Game cards
Each game card SHALL show both Managers in their colours, each with points so far, one mark per starter by 2.12.1.1.1, and the projected final, plus a win bar with the win probability and the starter with the largest win probability added so far.

**Traces to:** 2.12.1; 9.9.5
**Verified by:** Test: `tests/layout/test_next_week.py::test_card_parts`

#### Scenario: Live card
- **WHEN** tg1212 leads CheefWiggum 45.8 to 41.2 with 3 of 8 starters played and Blake Corum at +35
- **THEN** the card shows both scores, 8 starter marks for tg1212 of which 5 are rings, both projected finals, the win bar at 57% and "Blake Corum +35"

### Requirement: 2.12.7.5 Season table
The recap SHALL show every Manager's points in each regular-season week played through the recap's week, shaded by that week's rank from blue for the most to red for the fewest with a won or lost mark, the opponent's name in a dashed cell for each later regular-season week, and each Manager's record and points for.

**Rationale:** The heat table reads well at a glance (owner, round 2). Owner 2026-12-12: an early week's table left most of its width blank; the Season page's Week by Week (1.6.6) fills it with the opponents to come.
**Traces to:** 2.12.7; 2.13.8; 4.10.2
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_season_table`

#### Scenario: Week 11
- **WHEN** a visitor opens week 11
- **THEN** the table has a row for each of the 12 Managers with 11 shaded week cells and 3 dashed cells, Jdeguire's week 11 cell holds 39 in the deepest red with a lost mark, and the table scrolls inside its own box at 360 px

#### Scenario: Week 3
- **WHEN** a visitor opens week 3 of a 14-week regular season
- **THEN** each row has 3 shaded cells and 11 dashed cells naming the opponents of weeks 4 to 14

## ADDED Requirements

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
