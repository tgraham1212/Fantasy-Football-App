## ADDED Requirements

### Requirement: 4.1 ELO in the league data
Each league's site data SHALL carry each team's current rating mean, rounded to a whole number, and its signed change over the last rated week.

**Rationale:** Was the classic Forecast table's ELO columns; moved by next-cutover and reworded to the data the Season page reads.
**Traces to:** 4
**Verified by:** Test: `tests/test_export.py::test_export_carries_ratings_when_present`

#### Scenario: Ratings present
- **WHEN** a league with a rating file is exported
- **THEN** each team carries its whole-number ELO and its last-week change


### Requirement: 4.1.1 ELO before week one
After a season's draft and before its first scored week, the data SHALL carry the preseason (reverted) rating, the base the week-1 change is measured from.

**Rationale:** Moved from league-odds-site by next-cutover: the classic page it belonged to is retired, and the data it covers still feeds the site.
**Traces to:** 4.1
**Verified by:** Test: `tests/test_export.py::test_preseason_rating_shows_with_no_change_until_week_one`

#### Scenario: Before week one
- **WHEN** the export runs after the draft and before week 1 is scored
- **THEN** each team's ELO is its reverted preseason rating with no change


### Requirement: 4.1.2 Empty change
The exported change SHALL be empty when a Manager has only one rated week, before week 1, and when the change is zero.

**Rationale:** Moved from league-odds-site by next-cutover: the classic page it belonged to is retired, and the data it covers still feeds the site.
**Traces to:** 4.1
**Verified by:** Test: `tests/test_export.py::test_newcomer_with_one_rated_week_has_no_elo_change`

#### Scenario: Newcomer
- **WHEN** a Manager has one rated week
- **THEN** their exported change is empty


### Requirement: 4.1.4 No ratings yet
While no rating data exists, the export SHALL leave each team's ELO and change empty.

**Rationale:** Moved from league-odds-site by next-cutover: the classic page it belonged to is retired, and the data it covers still feeds the site.
**Traces to:** 4.1
**Verified by:** Test: `tests/test_export.py::test_exported_schema`

#### Scenario: No rating file
- **WHEN** a league has no rating file
- **THEN** each team's ELO and change are empty


### Requirement: 4.3.2 Vacant rosters left out
Only rosters held by a Manager in at least one stored season SHALL appear in the rating history.

**Rationale:** Was league-odds-site 4.2.5 (the classic rating chart); new ID because the chart is retired.
**Traces to:** 4.3
**Verified by:** Test: `tests/test_vacant_owner.py::test_never_owned_stays_vacant`

#### Scenario: Never held
- **WHEN** a roster had no Manager in any stored season
- **THEN** it has no rating history


### Requirement: 4.3.3 Inherited rosters
A roster without a Manager in a season SHALL be counted in the rating history of the Manager who held it before or after.

**Rationale:** Was league-odds-site 4.2.6; new ID because the rating chart is retired.
**Traces to:** 4.3
**Verified by:** Test: `tests/test_vacant_owner.py::test_owner_quit_before_the_year_ended`; Test: `tests/test_vacant_owner.py::test_vacant_in_the_first_stored_season_takes_the_later_owner`

#### Scenario: Manager quit mid-year
- **WHEN** a roster's Manager left before the season ended
- **THEN** its weeks count in that Manager's rating history


### Requirement: 4.3 Rating history exported
Each league's site data SHALL include every Manager's rating history (rating mean and career mean z-score for each rated week, with season and week), display name, and current or former status.

**Rationale:** Moved from league-odds-site by next-cutover: the classic page it belonged to is retired, and the data it covers still feeds the site.
**Traces to:** 4; 4.1
**Verified by:** Test: `tests/test_export.py::test_export_carries_ratings_when_present`

#### Scenario: History written
- **WHEN** a league with a rating file is exported
- **THEN** each Manager's rating history, name and status are in the data


### Requirement: 4.3.1 Export without ratings
The export SHALL succeed without a rating file, leaving the rating history out of the data.

**Rationale:** Moved from league-odds-site by next-cutover: the classic page it belonged to is retired, and the data it covers still feeds the site.
**Traces to:** 4.3
**Verified by:** Test: `tests/test_export.py::test_exported_schema`

#### Scenario: No rating file
- **WHEN** a league has no rating file
- **THEN** the export succeeds with no rating history


## MODIFIED Requirements

### Requirement: 4.6.6.1 Career mean z-score
Each Manager's career mean z-score SHALL be the mean of their weekly z-scores over every rated week they have played, never reset.

**Traces to:** 4.6.6
**Verified by:** Test: `tests/test_ratings.py::test_career_z_is_the_mean_of_weekly_z`; Test: `tests/test_ratings.py::test_career_z_spans_seasons_and_season_z_resets`

#### Scenario: Career mean spans seasons
- **WHEN** a Manager has z-scores of 1.0 and 0.0 in one season and −0.5 in the next
- **THEN** their career mean z after those three weeks is 0.17 (±0.01)
