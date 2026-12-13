## ADDED Requirements

### Requirement: 1.1.8.4 Projected bracket
Until Sleeper sets a playoff week's real pairings, that week's data SHALL carry the projected bracket, the 1 seed's side first and the 2 seed's side last.

**Rationale:** Was games-page 2.1.8 (new ID: the Games sub-tab is retired).
**Traces to:** 1.1.8; 2.12.6.1
**Verified by:** Test: `tests/test_forecast.py::test_projected_bracket_seeds_by_expectation_and_favourite_advances`; Test: `tests/test_forecast.py::test_real_pairings_only_after_the_previous_week_is_final`

#### Scenario: Pairings not yet set
- **WHEN** a playoff week's previous week is not final
- **THEN** the week's data carries the projected bracket, not real pairings


### Requirement: 1.1.8.4.1 Pairing frequency
Each projected playoff game SHALL carry how often that pairing happened in the simulations.

**Rationale:** Was games-page 2.1.8.1; new ID under its moved parent.
**Traces to:** 1.1.8.4
**Verified by:** Test: `tests/test_forecast.py::test_pairing_frequency`

#### Scenario: Projected game
- **WHEN** a projected playoff game is written
- **THEN** it carries the share of simulations in which that pairing happened


### Requirement: 1.1.8.4.2 Projected toilet bowl
In a league that plays a toilet bowl, the projected bracket SHALL include the projected toilet bowl games.

**Rationale:** Was games-page 2.1.8.3; new ID under its moved parent.
**Traces to:** 1.1.8.4
**Verified by:** Test: `tests/test_forecast.py::test_toilet_bowl_is_projected_and_advances_the_likelier_lower_scorer`

#### Scenario: Toilet bowl league
- **WHEN** a toilet bowl league's playoff week is projected
- **THEN** the projected bracket includes its toilet bowl games


### Requirement: 1.1.9.6 Bottom measure
Each league's site data SHALL carry one bottom measure per team: "#1 Pick" (finishing last) for a dynasty league with a consolation bracket, and "Avoid Loser's Bye" (finishing outside the bottom two) for every other league.

**Traces to:** 1.1.9
**Verified by:** Test: `tests/test_export.py::test_bottom_column_follows_league_settings`; Test: `tests/test_export.py::test_avoid_losers_bye_is_one_minus_bottom_two`

#### Scenario: Redraft league
- **WHEN** a league without a consolation bracket is exported
- **THEN** its bottom measure is Avoid Loser's Bye, one minus the bottom-two probability


### Requirement: 1.1.9.6.1 Bottom measure named in the data
The exported data SHALL name each league's bottom measure, so that the site applies no league-specific rules.

**Rationale:** Was league-odds-site 1.3.7.1; new ID under its moved parent.
**Traces to:** 1.1.9.6
**Verified by:** Test: `tests/test_export.py::test_bottom_column_follows_league_settings`

#### Scenario: Measure named
- **WHEN** a league is exported
- **THEN** its data names its bottom measure and label
