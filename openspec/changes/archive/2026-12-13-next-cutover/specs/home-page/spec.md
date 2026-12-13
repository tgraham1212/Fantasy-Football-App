## MODIFIED Requirements

### Requirement: 2.14 Home page
The Home tab at `/` SHALL show the current week of the shown league: its games, the Playoff Forecast movement, the record watch, the storylines and the last recap.

**Rationale:** Home answers "what is happening now" (owner, round 3; six-tab decision, round 4; board R3-Home).
**Traces to:** 2; 9.9.6
**Verified by:** Test: `tests/layout/test_next_home.py::test_game_board`

#### Scenario: Week 12 of the dynasty league, live
- **WHEN** a visitor opens `/index.html?league=dynasty` while week 12 is being played
- **THEN** the page shows "Week 12" with the Live badge, the 6 games of week 12, "Playoff Forecast, live", the record watch, "This week's storylines" and the week 11 recap card
