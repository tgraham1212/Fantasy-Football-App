## MODIFIED Requirements

### Requirement: 2.12 Week page
The Week tab at `/week.html` SHALL show every game of the shown week with both Managers, their scores and the win probability.

**Traces to:** 2; 9.9.6
**Verified by:** Test: `tests/layout/test_next_week.py::test_week_lists_every_game`

#### Scenario: Week 12 of the dynasty league
- **WHEN** a visitor opens `/week.html?league=dynasty&week=12`
- **THEN** the page lists all 6 games of week 12, each with both Managers, their scores and a win probability
