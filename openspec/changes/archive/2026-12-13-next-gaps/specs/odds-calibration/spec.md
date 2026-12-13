# Spec Delta

## ADDED Requirements

### Requirement: 7.9.3 Calibration page on the redesign
The page `/next/calibration.html`, titled "How Good Are These Forecasts?", SHALL show the figures of 7.9.1 inside the redesign's page shell.

**Rationale:** The calibration page needs a `/next/` home before the cutover (owner 2026-12-12); it keeps its file name, so its address still works after the move.
**Traces to:** 7.9; 9.9
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_calibration_page_figures`

#### Scenario: A published report
- **WHEN** a visitor opens `/next/calibration.html` with a calibration report published
- **THEN** the page shows the redesign's header, the season outcome chart with its counts, score coverage, Brier skill, the lineup gap per league, the report date, the seasons covered, the residual scale and the caveats

### Requirement: 7.9.3.1 Forecasts explained on the redesign
The redesign's calibration page SHALL explain how the Forecasts are made as 8.1 sets out, with the live model numbers of 8.1.1 and the model switches of 8.1.2.

**Traces to:** 7.9.3; 8.1
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_calibration_explains_the_model`

#### Scenario: Replacement levels
- **WHEN** the page shows with the dynasty league's replacement levels exported
- **THEN** its "How the Forecasts Are Made" section lists the dynasty replacement level for each position and states whether the replacement floor and roster drift were on, with the N used

### Requirement: 7.9.3.2 Calibration charts explain themselves
Each chart on the redesign's calibration page SHALL have a legend, its value on hover and keyboard focus, and a table view of its numbers.

**Rationale:** Owner 2026-11-30: headers and legends first, then hover, before any caption.
**Traces to:** 7.9.3; 9
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_calibration_charts`

#### Scenario: Season outcome chart
- **WHEN** a visitor opens the season outcome chart's table view
- **THEN** a table lists each bin's Forecast, observed rate and count

### Requirement: 7.9.3.3 Calibration not yet run on the redesign
Without a published report the redesign's calibration page SHALL say that calibration has not been run.

**Traces to:** 7.9.3; 7.9.2
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_calibration_not_run`

#### Scenario: No report
- **WHEN** the site data holds no calibration report
- **THEN** the page reads "Calibration has not been run yet" and shows no chart

### Requirement: 7.9.3.4 Calibration page on phones
At 360 to 440 px the redesign's calibration page SHALL show every figure with no sideways page scroll, wide tables scrolling inside their own box.

**Traces to:** 7.9.3; 9.2
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_method_pages_on_phones`

#### Scenario: 360 px
- **WHEN** the page shows at 360 px
- **THEN** the page is no wider than the screen and every chart and table is in view or scrolls inside its own box

### Requirement: 7.9.3.5 Calibration page linked
The redesign's Season page, below its standings, and Home, below its Forecast movement chart, SHALL each link to the redesign's calibration page.

**Rationale:** The classic page linked it from every league page; on the redesign it sits where the Forecasts are read.
**Traces to:** 7.9.3; 1.6.2
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_calibration_linked`

#### Scenario: From Season
- **WHEN** a visitor presses "How good are these Forecasts?" under the dynasty standings
- **THEN** `/next/calibration.html` opens
