# Spec Delta

## MODIFIED Requirements

### Requirement: 1.6.7 Draft and Preseason cards
Season SHALL end with a card for the shown season's draft, opening that draft on History's Drafts tab, and a card for its preseason grades, opening that season's Preseason tab on the current site.

**Rationale:** Every draft now has its `/next/` home on History (owner 2026-11-30); the Preseason detail stays on the current site until it has one.
**Traces to:** 1.6; 4.11; 1.5
**Verified by:** Test: `tests/layout/test_next_season.py::test_detail_cards`

#### Scenario: 2026
- **WHEN** the dynasty Season page shows 2026
- **THEN** "2026 Draft" opens `history.html?league=dynasty&tab=drafts&draft=2026` and "2026 Preseason Grades" opens `../#dynasty/league/preseason/2026`
