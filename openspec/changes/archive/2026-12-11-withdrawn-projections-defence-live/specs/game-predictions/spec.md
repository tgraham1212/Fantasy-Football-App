# Spec Delta

## ADDED Requirements

### Requirement: 2.5.4 Withdrawn starter in the record
In a Forecast of record, a starter whose Projection for the week is marked withdrawn SHALL count as 0 projected points in place of his last logged projection.

**Rationale:** The log holds the total from before Sleeper withdrew it; what was known at kickoff is that he was out.
**Traces to:** 2.5; 6.3.6.1
**Verified by:** Test: `tests/test_games.py::test_record_counts_a_withdrawn_starter_as_zero`

#### Scenario: Started while out
- **WHEN** a Manager's week-12 starter was logged at 13.6 and his Projection is marked withdrawn
- **THEN** the week-12 record simulates him at 0 and his win probability added is measured against 0
