## ADDED Requirements

### Requirement: 3.3.8.4 Manager of a Player-season
The Manager given for a Player-season SHALL be the one whose roster held the Player at the end of that season, or holds the Player now in the season in progress.

**Rationale:** Was war-leaderboard-page 3.2.4; new ID because the leaderboard is retired.
**Traces to:** 3.3.8
**Verified by:** Test: `tests/test_war.py::test_owner_attribution`; Test: `tests/test_war.py::test_build_war_weekly_cut_and_in_progress_owner`

#### Scenario: Traded mid-season
- **WHEN** a Player changed rosters during a finished season
- **THEN** the Player-season is given to the Manager holding the Player at the season's end


### Requirement: 3.3.8.5 Stat totals
Every stat in the WAR data SHALL be a season total from the stored stat lines, except points allowed per game, the mean over games played.

**Rationale:** Was war-leaderboard-page 3.2.6.1; new ID because the leaderboard is retired.
**Traces to:** 3.3.8
**Verified by:** Test: `tests/test_war.py::test_stat_totals_sum_and_points_allowed_per_game`

#### Scenario: Defence
- **WHEN** a defence's season is written
- **THEN** its points allowed is the mean per game played and its other stats are totals


### Requirement: 3.3.8.3 WAR data exported
Each league's site data SHALL include, in one file per season with a WAR file, every qualifying Player's name, position, NFL team, Manager, games, points, position stats and WAR, the season's cut and the week it runs through.

**Rationale:** Was war-leaderboard-page 3.2.9; new ID because the Player WAR sub-tab is retired. The Players and Player pages read the files.
**Traces to:** 3.3.8; 3
**Verified by:** Test: `tests/test_export.py::test_export_writes_war_leaderboards_index_and_walkthrough`

#### Scenario: Season with WAR
- **WHEN** a league with WAR files is exported
- **THEN** each season has a WAR data file with every qualifying Player


### Requirement: 3.3.8.3.1 Export without WAR
The export SHALL succeed for a league with no WAR files, leaving the WAR entry out of the league index.

**Rationale:** Was war-leaderboard-page 3.2.9.1; new ID under its moved parent.
**Traces to:** 3.3.8.3
**Verified by:** Test: `tests/test_export.py::test_export_without_war_files_has_no_war_entry`

#### Scenario: No WAR files
- **WHEN** a league has no WAR files
- **THEN** the export succeeds and the index has no WAR entry


## MODIFIED Requirements

### Requirement: 3.3 Wins above replacement
A Player's WAR for a league-season SHALL be his expected wins over the regular-season weeks he was active, minus the expected wins of a Player scoring the position's replacement level in those weeks, both with the same season constants.

**Rationale:** Calculations.txt section 16.
**Traces to:** 3
**Verified by:** Test: `tests/test_war.py::test_replacement_season_has_zero_war_and_spec_example_gives_154`

#### Scenario: Replacement season
- **WHEN** a Player's score equals the replacement level in every week
- **THEN** his WAR is 0

#### Scenario: Above replacement
- **WHEN** a Player's weekly win probabilities sum to 7.70 and the replacement baseline is 6.16
- **THEN** his WAR is 1.54
