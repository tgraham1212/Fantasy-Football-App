## ADDED Requirements

### Requirement: 4.8.8 Best season WAR
The league records file SHALL give, overall and per position, the top 25 Player seasons by WAR, each with the Manager who earned the most of it on the roster and the number of other Managers who shared it.

**Rationale:** Board R8-RecordBook's Best season WAR list; owner decision 2026-11-29 names the main holder of a split season (roster-war 3.3.9).
**Traces to:** 4.8; 3.3.9
**Verified by:** Test: `tests/test_league_records.py::test_player_war_records`

#### Scenario: Dynasty best season WAR
- **WHEN** `python -m ffapp build` runs
- **THEN** the dynasty file's best season WAR list starts with Christian McCaffrey's 3.21 in 2025 for khar432, within 0.01

#### Scenario: Split season
- **WHEN** Josh Jacobs's 2022 dynasty season of 2.64 WAR was earned on two rosters, most of it on alwaysflexin's
- **THEN** his entry names alwaysflexin and one other Manager

### Requirement: 4.8.8.1 Career WAR
The league records file SHALL give, overall and per position, the top 25 Players by WAR summed over every stored season, each with his first and last season.

**Rationale:** Board R8-RecordBook's Career WAR list.
**Traces to:** 4.8.8; 3.3
**Verified by:** Test: `tests/test_league_records.py::test_player_war_records`

#### Scenario: Dynasty career WAR
- **WHEN** `python -m ffapp build` runs
- **THEN** the dynasty file's career WAR list starts with Christian McCaffrey, 10.37 from 2022 to 2026, within 0.01

### Requirement: 4.8.9 Record Book lists
The build SHALL write, per league, a Record Book file holding, for every team and Player record list, each entry in the top 25 under any Manager, current-season and position filter, with its league and position rank.

**Rationale:** Owner notes on the first build (2026-11-29): filtered lists fill with entries ranked against the whole league.
**Traces to:** 4.8; 4.8.2
**Verified by:** Test: `tests/test_league_records.py::test_record_book_lists`

#### Scenario: A Manager outside the top 25
- **WHEN** a Manager's best highest score ranks 61st in the league's history and they have 40 scores in all
- **THEN** the Record Book file holds that Manager's top 25 highest scores, the first with rank 61

#### Scenario: Biggest blowout counts the winner
- **WHEN** a Manager lost a game by 90 points
- **THEN** that game counts toward the winner's biggest blowouts only, while the closest game and the combined scores count for both Managers

### Requirement: 4.8.9.1 Career entries by Manager
For the Manager filter, a Player's career points, career WAR and titles SHALL count for the Manager who gained the most of that value with him on the roster, ties going to the Manager with more weeks of him on the roster.

**Rationale:** Owner notes on the first build (2026-11-29).
**Traces to:** 4.8.9; 3.3.9
**Verified by:** Test: `tests/test_league_records.py::test_record_book_lists`

#### Scenario: Two Managers
- **WHEN** a quarterback scored 700 career points for Manager A and 800 for Manager B
- **THEN** his career points entry, with its 1,500 total and league rank, appears in Manager B's list only
