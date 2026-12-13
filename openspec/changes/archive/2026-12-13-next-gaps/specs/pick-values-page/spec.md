# Spec Delta

## ADDED Requirements

### Requirement: 8.3.6 Pick values page on the redesign
The page `/next/pick-values.html`, titled "How Pick Values Work", SHALL show the group values table, the charts, the method and the credits of 8.3.1 to 8.3.3 inside the redesign's page shell.

**Rationale:** The pick values page needs a `/next/` home before the cutover (owner 2026-12-12); it keeps its file name, so its address still works after the move.
**Traces to:** 8.3; 9.9
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_pick_values_page`

#### Scenario: Built values
- **WHEN** a visitor opens `/next/pick-values.html` with pick values built
- **THEN** the page shows the redesign's header, the nine-group table, the three charts, "How the Values Are Made" and the credit to Dynasty League Football and mizelle.net

### Requirement: 8.3.6.1 Pick value charts explain themselves
Each chart on the redesign's pick values page SHALL have a legend, its value on hover and keyboard focus, and a table view of its numbers.

**Traces to:** 8.3.6; 8.3.2
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_pick_value_charts`

#### Scenario: Value by draft slot
- **WHEN** a visitor opens the slot chart's table view
- **THEN** a table lists each slot's mean WAR

### Requirement: 8.3.6.2 Pick values page on phones
At 360 to 440 px the redesign's pick values page SHALL show every table and chart with no sideways page scroll, wide tables scrolling inside their own box.

**Traces to:** 8.3.6; 9.2
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_method_pages_on_phones`

#### Scenario: 390 px
- **WHEN** the page shows at 390 px
- **THEN** the page is no wider than the screen and the group table scrolls inside its own box

### Requirement: 8.3.6.3 Pick values not yet built on the redesign
Without a pick values file the redesign's pick values page SHALL say that pick values have not been built.

**Traces to:** 8.3.6; 8.3.5
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_pick_values_not_built`

#### Scenario: No file
- **WHEN** the site data holds no pick values file
- **THEN** the page reads "Pick values have not been built yet" and shows no chart

### Requirement: 8.3.6.4 Pick values page linked
The redesign's "How Trades Are Scored" and "How Drafts Are Graded" pages SHALL link to the redesign's pick values page.

**Traces to:** 8.3.6; 4.14.9.7.1; 4.14.10.12.1
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_pick_values_linked`

#### Scenario: From How Trades Are Scored
- **WHEN** a visitor presses "How Pick Values Work" on `/next/trades-scored.html`
- **THEN** `/next/pick-values.html` opens, not the classic page
