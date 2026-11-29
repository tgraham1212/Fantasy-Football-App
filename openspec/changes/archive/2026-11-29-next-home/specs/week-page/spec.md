# Spec Delta

## MODIFIED Requirements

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
