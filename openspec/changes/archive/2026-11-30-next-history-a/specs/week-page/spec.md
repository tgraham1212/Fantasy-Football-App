## ADDED Requirements

### Requirement: 2.12.7.4.1 Record line links to the Record Book
The recap's record line SHALL link to the History Record Book showing that record's category.

**Rationale:** Carried from next-week-final: the record line gains its link once History exists (owner, 2026-11-29).
**Traces to:** 2.12.7.4; 4.14.6
**Verified by:** Test: `tests/layout/test_next_week_final.py::test_record_band`

#### Scenario: Week 11
- **WHEN** a visitor follows the week 11 record line about Jdeguire's 38.7
- **THEN** the History Record Book opens on Lowest score
