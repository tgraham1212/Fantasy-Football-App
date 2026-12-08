# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: 4.14.5 Former Manager card`
- TO: `### Requirement: 4.14.5 Former Manager address`

## MODIFIED Requirements

### Requirement: 4.14.5 Former Manager address
`history.html?manager=<id>` SHALL open that Manager's club page in the shown league.

**Rationale:** Owner decision 2026-12-08: a former Manager has a full club page (4.16.4.4), which holds what the History card held. The address is kept so saved links work.
**Traces to:** 4.14; 4.16
**Verified by:** Test: `tests/layout/test_next_history.py::test_former_manager_address`

#### Scenario: Hildebrand009
- **WHEN** a visitor opens `history.html?league=dynasty&manager=795789754338783232`
- **THEN** the club page of that Manager opens with `league=dynasty`, reading 2022, 1 season, 6–8 and 42.9%
