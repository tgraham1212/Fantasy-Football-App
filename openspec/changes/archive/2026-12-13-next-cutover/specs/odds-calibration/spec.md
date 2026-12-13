## MODIFIED Requirements

### Requirement: 7.9 Calibration page
The site SHALL have a calibration page titled "How Good Are These Forecasts?", linked from the Season page and Home.

**Traces to:** 7; 9
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_calibration_linked`

#### Scenario: Open the page
- **WHEN** a visitor follows the footer link on a league page
- **THEN** the calibration page opens with its title


### Requirement: 7.9.2 Calibration not yet run
Without a published report, the calibration page SHALL say that calibration has not been run.

**Traces to:** 7.9
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_calibration_not_run`

#### Scenario: Calibration not yet run
- **WHEN** the site is published without a calibration report
- **THEN** the calibration page says calibration has not been run and the league pages work as before


### Requirement: 8.1.1 Live model numbers
The explanation SHALL show each league's current replacement level per position and how much of a 20-point edge the model expects a team to keep 2 and 12 weeks ahead, from the published drift fit.

**Traces to:** 8.1; 1.1.6
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_calibration_explains_the_model`

#### Scenario: Edge kept
- **WHEN** the redraft drift slopes are 0.89 at two weeks and 0.73 at twelve
- **THEN** the page says a team 20 points better keeps about 18 points two weeks out and 15 twelve weeks out


### Requirement: 8.1.2 Model switches stated
The calibration page SHALL state whether the replacement floor and roster drift were on for the shown report, and the N used.

**Traces to:** 8.1; 7.7
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_calibration_explains_the_model`

#### Scenario: Switches stated
- **WHEN** the calibration page shows a report run with both switches on and N of 5
- **THEN** it says "replacement floor on (best 5 free agents)" and "roster drift on"


### Requirement: 7.9.3 Calibration page on the redesign
The page `/calibration.html`, titled "How Good Are These Forecasts?", SHALL show the figures of 7.9.1 inside the redesign's page shell.

**Rationale:** The calibration page needs a `/next/` home before the cutover (owner 2026-12-12); it keeps its file name, so its address still works after the move.
**Traces to:** 7.9; 9.9
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_calibration_page_figures`

#### Scenario: A published report
- **WHEN** a visitor opens `/calibration.html` with a calibration report published
- **THEN** the page shows the redesign's header, the season outcome chart with its counts, score coverage, Brier skill, the lineup gap per league, the report date, the seasons covered, the residual scale and the caveats


### Requirement: 7.9.3.5 Calibration page linked
The redesign's Season page, below its standings, and Home, below its Forecast movement chart, SHALL each link to the redesign's calibration page.

**Rationale:** The classic page linked it from every league page; on the redesign it sits where the Forecasts are read.
**Traces to:** 7.9.3; 1.6.2
**Verified by:** Test: `tests/layout/test_next_method_pages.py::test_calibration_linked`

#### Scenario: From Season
- **WHEN** a visitor presses "How good are these Forecasts?" under the dynasty standings
- **THEN** `/calibration.html` opens
