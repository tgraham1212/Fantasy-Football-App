## ADDED Requirements

### Requirement: 4.11.4.2 Rank over all drafts
Each Manager's row of the all-drafts summary SHALL carry the Manager's rank by total WAR above slot or expected WAR, counted among the Managers with a pick, highest first, equal totals sharing a rank.

**Rationale:** Board R16-ManagerTabs, sections 2 and 3: the WAR Against Slot tile reads "12th of 16". The page draws a rank the build writes.
**Traces to:** 4.11.4
**Verified by:** Test: `tests/test_draft.py::test_all_drafts_rank`

#### Scenario: Sixteen Managers
- **WHEN** sixteen Managers have made a pick and eleven have a higher total than one of them
- **THEN** that Manager's rank is 12 of 16

#### Scenario: Equal totals
- **WHEN** two Managers have the same total and no Manager has a higher one
- **THEN** both carry rank 1
