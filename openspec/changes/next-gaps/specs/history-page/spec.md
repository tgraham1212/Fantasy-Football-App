# Spec Delta

## ADDED Requirements

### Requirement: 4.14.9.5.3.5.1 Every tree checked
Every trade tree of both leagues SHALL be checked against 4.14.9.5.3.5 with the site's own tree layout, outside a browser, on each test run.

**Rationale:** The browser check covers two trees; this covers all (before-cutover item, owner 2026-11-30).
**Traces to:** 4.14.9.5.3.5
**Verified by:** Test: `tests/test_tree_layout.py::test_every_tree_laid_out`

#### Scenario: A new trade
- **WHEN** a new dynasty trade extends a tree so that two of its lines would share a stretch
- **THEN** the test fails, naming the league, the tree's first trade and the two lines
