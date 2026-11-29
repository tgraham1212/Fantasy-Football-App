# Spec Delta

## ADDED Requirements

### Requirement: 2.6.3 Roster groups recorded
While a week is current, the committed week file SHALL hold each team's IR and taxi Players as of the latest run, and keep them unchanged once the week is final.

**Rationale:** The roster file holds only the current roster, so a week's IR and taxi groups are lost when it changes.
**Traces to:** 2.6; 6
**Verified by:** Test: `tests/test_games.py::test_current_week_records_roster_groups`; Test: `tests/test_games.py::test_final_week_keeps_its_roster_groups`

#### Scenario: Activated after the week
- **WHEN** a Player is on IR at the last run of week 11 and is activated on the Tuesday after
- **THEN** week 11's committed file still lists him in IR

#### Scenario: Unchanged roster
- **WHEN** a run finds the same IR and taxi Players as the stored record
- **THEN** the committed week file is left unchanged

### Requirement: 2.7.3.1 Views rebuilt when the week closes
When a week turns final while its stored views are still the live week's, the next run SHALL rebuild both views from the week's record.

**Rationale:** Live views hold only the starters locked at the last live refresh; the record holds every starter.
**Traces to:** 2.7.3; 2.7
**Verified by:** Test: `tests/test_games.py::test_live_views_are_rebuilt_once_the_week_is_final`

#### Scenario: Week 11 closes
- **WHEN** week 11 is final and its stored Actual view is from the live refresh
- **THEN** the next run replaces both views with views built from week 11's record, and the Actual view is no longer marked live
