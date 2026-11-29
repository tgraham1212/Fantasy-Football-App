# Spec Delta

## ADDED Requirements

### Requirement: 2.9.6.1 Every starter in a finished week
In a finished week's Actual view, every starter with a score SHALL carry his win probability added.

**Traces to:** 2.9.6; 2.1.12
**Verified by:** Test: `tests/test_wpa.py::test_finished_week_actual_view_has_every_starters_wpa`

#### Scenario: Week that was live during a refresh
- **WHEN** week 11 was live during refreshes and is now final
- **THEN** all 8 starters of each dynasty team in its Actual view carry a win probability added
