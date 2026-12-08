# Spec Delta

## MODIFIED Requirements

### Requirement: 9.9.5 Fixed Manager colours
Each current Manager SHALL keep one colour on every `/next/` page, league view and season, set once for the person in the Manager directory and chosen from 6 hues in 2 lightnesses, with no hue within 20 degrees of blue (250) or red (25), and former Managers shown in grey.

**Rationale:** Blue and red already mean better and worse. Owner decision 2026-12-08: the colour follows the person across leagues.
**Traces to:** 9.9; 9.7
**Verified by:** Test: `tests/test_next_site.py::test_manager_colours_fixed_and_clear_of_blue_and_red`

#### Scenario: Same Manager, two seasons
- **WHEN** a Manager appears in the 2024 and 2026 seasons
- **THEN** both show the colour set for that Manager in the Manager directory

#### Scenario: Same person, two leagues
- **WHEN** a person holds a roster in the dynasty league and in the redraft league
- **THEN** both leagues show that person in the same colour

#### Scenario: Manager left the league
- **WHEN** a former Manager appears in a past season
- **THEN** that Manager is drawn in grey

## ADDED Requirements

### Requirement: 9.9.5.2 Colours distinct within a league
The build SHALL stop, with a message naming the league and the Managers, when two current Managers of one league have the same colour slot or a current Manager has none.

**Rationale:** One directory serves both leagues, so the once-per-league rule can no longer be checked when the configuration is read; it needs the rosters.
**Traces to:** 9.9.5; 4.5.13
**Verified by:** Test: `tests/test_manager_directory.py::test_colours_distinct_within_a_league`

#### Scenario: Two current Managers in one slot
- **WHEN** two current Managers of the dynasty league both have h1-light
- **THEN** the build stops and names both

#### Scenario: A slot shared across leagues
- **WHEN** a dynasty-only Manager and a redraft-only Manager both have h2-deep
- **THEN** the build runs
