# Spec Delta

## ADDED Requirements

### Requirement: 5.2.3.2 Leaders in the bundle
Each hot run's bundle SHALL carry each league's leaders file rebuilt with the stat lines the run read.

**Rationale:** Owner 2026-12-12: the strip's week leaders move with the scores during games.
**Traces to:** 5.2.3; 5.2.5; 6.4.3.1
**Verified by:** Test: `tests/test_hot.py::test_bundle_carries_the_leaders`

#### Scenario: A touchdown between cold runs
- **WHEN** a running back's touchdown reaches the stats source after the last cold run and lifts him to the top of the week's RB points
- **THEN** the next hot run's bundle lists him first in that league's week RB list
